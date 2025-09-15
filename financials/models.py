from django.db import models, IntegrityError
from django.db.models import Q, Sum
from registration.models import Student
from django.utils import timezone
import logging

# Set up logging
logger = logging.getLogger(__name__)

class FeeStructure(models.Model):
    CLASS_CHOICES = (
        ('S1', 'Senior 1'),
        ('S2', 'Senior 2'),
        ('S3', 'Senior 3'),
        ('S4', 'Senior 4'),
        ('S5', 'Senior 5'),
        ('S6', 'Senior 6'),
    )
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_fixed = models.BooleanField(default=True)
    class_level = models.CharField(max_length=2, choices=CLASS_CHOICES, blank=True, null=True, help_text="Leave blank for fees applicable to all classes.")
    term = models.CharField(max_length=10, choices=(('1', 'Term 1'), ('2', 'Term 2'), ('3', 'Term 3')), default='1')
    academic_year = models.IntegerField()

    def __str__(self):
        class_str = self.get_class_level_display() if self.class_level else "All Classes"
        return f"{self.name} ({class_str}, Term {self.term}, {self.academic_year}) - UGX {self.amount}"

    class Meta:
        verbose_name = "Fee Structure"
        verbose_name_plural = "Fee Structures"

class StudentAccount(models.Model):
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    fee = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    receipt_number = models.CharField(max_length=50, blank=True, null=True, unique=True)
    payment_date = models.DateTimeField(blank=True, null=True)
    cleared = models.BooleanField(default=False)
    updated_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, limit_choices_to={'groups__name': 'Bursar'})

    def generate_receipt_number(self):
        """Generate a unique receipt number in the format RcT-0000001."""
        prefix = "RcT-"
        max_retries = 5
        attempt = 0

        while attempt < max_retries:
            try:
                last_account = StudentAccount.objects.filter(
                    receipt_number__startswith=prefix
                ).order_by('-receipt_number').first()

                if last_account and last_account.receipt_number:
                    try:
                        last_number = int(last_account.receipt_number.replace(prefix, ""))
                        new_number = last_number + 1
                    except (ValueError, TypeError) as e:
                        logger.error(f"Error parsing receipt number '{last_account.receipt_number}': {e}")
                        new_number = 1
                else:
                    new_number = 1

                new_receipt = f"{prefix}{new_number:07d}"
                if not StudentAccount.objects.filter(receipt_number=new_receipt).exists():
                    return new_receipt
                else:
                    logger.warning(f"Receipt number {new_receipt} already exists, retrying...")
                    attempt += 1
                    continue

            except Exception as e:
                logger.error(f"Error generating receipt number (attempt {attempt + 1}): {e}")
                attempt += 1
                new_number = attempt

        raise ValueError("Failed to generate a unique receipt number after multiple attempts.")

    def save(self, *args, **kwargs):
        try:
            if not self.receipt_number:
                self.receipt_number = self.generate_receipt_number()
            if not self.payment_date:
                self.payment_date = timezone.now()
            if self.amount_paid >= self.fee.amount:
                self.cleared = True
            else:
                self.cleared = False
            super().save(*args, **kwargs)

            # Update student's financial clearance
            class_level = self.student.application.class_applying
            latest_registration = self.student.registrations.order_by('-registered_at').first()
            term = latest_registration.term if latest_registration else self.fee.term
            academic_year = self.student.application.created_at.year
            logger.debug(f"Student: {self.student}, Class: {class_level}, Term: {term}, Year: {academic_year}")

            required_fees = FeeStructure.objects.filter(
                Q(class_level=class_level) | Q(class_level__isnull=True),
                term=term,
                academic_year=academic_year
            )
            accounts = StudentAccount.objects.filter(student=self.student, fee__in=required_fees)
            if required_fees.count() == accounts.count() and all(acc.cleared for acc in accounts):
                self.student.financial_clearance = True
            else:
                self.student.financial_clearance = False
            self.student.save()

            # Check for meal card and student pass eligibility (40% payment threshold)
            total_fees = required_fees.aggregate(total=Sum('amount'))['total'] or 0
            total_paid = accounts.aggregate(total=Sum('amount_paid'))['total'] or 0
            payment_percentage = (total_paid / total_fees * 100) if total_fees > 0 else 0
            logger.debug(f"Student: {self.student}, Total Fees: {total_fees}, Total Paid: {total_paid}, Payment %: {payment_percentage:.2f}")

            if payment_percentage >= 40:
                # Generate MealCard
                meal_card, created = MealCard.objects.get_or_create(
                    student=self.student,
                    term=term,
                    academic_year=academic_year,
                    defaults={
                        'issued_by': self.updated_by,
                        'issued_date': timezone.now(),
                        'is_valid': True,
                    }
                )
                if created:
                    logger.info(f"MealCard created for {self.student}, Term {term}, Year {academic_year}")
                else:
                    logger.debug(f"MealCard already exists for {self.student}, Term {term}, Year {academic_year}")

                # Generate StudentPass
                student_pass, created = StudentPass.objects.get_or_create(
                    student=self.student,
                    term=term,
                    academic_year=academic_year,
                    defaults={
                        'issued_by': self.updated_by,
                        'issued_date': timezone.now(),
                        'is_valid': True,
                        'percentage_cleared': round(payment_percentage, 2),
                    }
                )
                if created:
                    logger.info(f"StudentPass created for {self.student}, Term {term}, Year {academic_year}, % Cleared: {payment_percentage:.2f}")
                else:
                    # Update percentage_cleared if pass exists
                    student_pass.percentage_cleared = round(payment_percentage, 2)
                    student_pass.save()
                    logger.debug(f"StudentPass updated for {self.student}, Term {term}, Year {academic_year}, % Cleared: {payment_percentage:.2f}")

        except (ValueError, IntegrityError) as e:
            logger.error(f"Error saving StudentAccount for student {self.student}: {e}")
            raise ValueError(f"Error processing payment: {str(e)}")

    def __str__(self):
        return f"{self.student} - {self.fee} - {'Cleared' if self.cleared else 'Pending'}"

    class Meta:
        verbose_name = "Student Account"
        verbose_name_plural = "Student Accounts"

class ClearanceCard(models.Model):
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    term = models.CharField(max_length=10, choices=(('1', 'Term 1'), ('2', 'Term 2'), ('3', 'Term 3')))
    academic_year = models.IntegerField()
    cleared = models.BooleanField(default=False)
    issued_date = models.DateTimeField(auto_now_add=True)
    issued_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, limit_choices_to={'groups__name': 'Bursar'})

    def __str__(self):
        return f"{self.student} - Term {self.term} {self.academic_year} - {'Cleared' if self.cleared else 'Pending'}"

    class Meta:
        verbose_name = "Clearance Card"
        verbose_name_plural = "Clearance Cards"

class MealCard(models.Model):
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    term = models.CharField(max_length=10, choices=(('1', 'Term 1'), ('2', 'Term 2'), ('3', 'Term 3')))
    academic_year = models.IntegerField()
    issued_date = models.DateTimeField(auto_now_add=True)
    issued_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, limit_choices_to={'groups__name': 'Bursar'})
    is_valid = models.BooleanField(default=True)
    card_number = models.CharField(max_length=20, unique=True, blank=True)

    def generate_card_number(self):
        """Generate a unique card number in the format MC-0000001."""
        prefix = "MC-"
        max_retries = 5
        attempt = 0

        while attempt < max_retries:
            try:
                last_card = MealCard.objects.filter(
                    card_number__startswith=prefix
                ).order_by('-card_number').first()

                if last_card and last_card.card_number:
                    try:
                        last_number = int(last_card.card_number.replace(prefix, ""))
                        new_number = last_number + 1
                    except (ValueError, TypeError) as e:
                        logger.error(f"Error parsing card number '{last_card.card_number}': {e}")
                        new_number = 1
                else:
                    new_number = 1

                new_card_number = f"{prefix}{new_number:07d}"
                if not MealCard.objects.filter(card_number=new_card_number).exists():
                    return new_card_number
                else:
                    logger.warning(f"Card number {new_card_number} already exists, retrying...")
                    attempt += 1
                    continue

            except Exception as e:
                logger.error(f"Error generating card number (attempt {attempt + 1}): {e}")
                attempt += 1
                new_number = attempt

        raise ValueError("Failed to generate a unique card number after multiple attempts.")

    def save(self, *args, **kwargs):
        if not self.card_number:
            self.card_number = self.generate_card_number()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Meal Card {self.card_number} - {self.student} - Term {self.term} {self.academic_year}"

    class Meta:
        verbose_name = "Meal Card"
        verbose_name_plural = "Meal Cards"
        unique_together = ['student', 'term', 'academic_year']

class StudentPass(models.Model):
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    term = models.CharField(max_length=10, choices=(('1', 'Term 1'), ('2', 'Term 2'), ('3', 'Term 3')))
    academic_year = models.IntegerField()
    issued_date = models.DateTimeField(auto_now_add=True)
    issued_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, limit_choices_to={'groups__name': 'Bursar'})
    is_valid = models.BooleanField(default=True)
    permit_number = models.CharField(max_length=20, unique=True, blank=True)
    percentage_cleared = models.FloatField(help_text="Percentage of total fees cleared for the term")

    def generate_permit_number(self):
        """Generate a unique permit number in the format SP-0000001."""
        prefix = "SP-"
        max_retries = 5
        attempt = 0

        while attempt < max_retries:
            try:
                last_pass = StudentPass.objects.filter(
                    permit_number__startswith=prefix
                ).order_by('-permit_number').first()

                if last_pass and last_pass.permit_number:
                    try:
                        last_number = int(last_pass.permit_number.replace(prefix, ""))
                        new_number = last_number + 1
                    except (ValueError, TypeError) as e:
                        logger.error(f"Error parsing permit number '{last_pass.permit_number}': {e}")
                        new_number = 1
                else:
                    new_number = 1

                new_permit_number = f"{prefix}{new_number:07d}"
                if not StudentPass.objects.filter(permit_number=new_permit_number).exists():
                    return new_permit_number
                else:
                    logger.warning(f"Permit number {new_permit_number} already exists, retrying...")
                    attempt += 1
                    continue

            except Exception as e:
                logger.error(f"Error generating permit number (attempt {attempt + 1}): {e}")
                attempt += 1
                new_number = attempt

        raise ValueError("Failed to generate a unique permit number after multiple attempts.")

    def save(self, *args, **kwargs):
        if not self.permit_number:
            self.permit_number = self.generate_permit_number()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Student Pass {self.permit_number} - {self.student} - Term {self.term} {self.academic_year}"

    class Meta:
        verbose_name = "Student Pass"
        verbose_name_plural = "Student Passes"
        unique_together = ['student', 'term', 'academic_year']