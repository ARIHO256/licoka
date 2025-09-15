$(document).ready(function() {
    // Filter classes based on level
    $('#id_level').change(function() {
        var level = $(this).val();
        $.ajax({
            url: '/admissions/get_classes/',
            data: { 'level': level },
            success: function(data) {
                $('#id_class_applying').empty();
                $.each(data.classes, function(index, class_name) {
                    $('#id_class_applying').append('<option value="' + class_name[0] + '">' + class_name[1] + '</option>');
                });
            }
        });
    });

    // Filter subjects based on level
    $('#id_level').change(function() {
        var level = $(this).val();
        $.ajax({
            url: '/admissions/get_subjects/',
            data: { 'level': level },
            success: function(data) {
                $('.subject-formset select[name$="-subject"]').each(function() {
                    $(this).empty();
                    $.each(data.subjects, function(index, subject) {
                        $(this).append('<option value="' + subject.id + '">' + subject.name + '</option>');
                    });
                });
            }
        });
    });
});


document.addEventListener('DOMContentLoaded', function() {
    // Dynamic class selection based on level
    const levelSelect = document.getElementById('id_level');
    const classSelect = document.getElementById('id_class_applying');
    if (levelSelect && classSelect) {
      levelSelect.addEventListener('change', function() {
        const level = this.value;
        fetch(`/admissions/get_classes/?level=${level}`)
          .then(response => response.json())
          .then(data => {
            classSelect.innerHTML = '<option value="">Select Class</option>';
            data.classes.forEach(cls => {
              const option = document.createElement('option');
              option.value = cls[0];
              option.text = cls[1];
              classSelect.appendChild(option);
            });
          })
          .catch(error => console.error('Error fetching classes:', error));
      });
    }
  
    // Dynamic subject selection based on level
    const subjectSelects = document.querySelectorAll('.subject-formset select[name$="-subject"]');
    if (levelSelect && subjectSelects.length) {
      levelSelect.addEventListener('change', function() {
        const level = this.value;
        fetch(`/admissions/get_subjects/?level=${level}`)
          .then(response => response.json())
          .then(data => {
            subjectSelects.forEach(select => {
              select.innerHTML = '<option value="">Select Subject</option>';
              data.subjects.forEach(subject => {
                const option = document.createElement('option');
                option.value = subject.id;
                option.text = subject.name;
                select.appendChild(option);
              });
            });
          })
          .catch(error => console.error('Error fetching subjects:', error));
      });
    }
  
    // Dynamic formset addition
    window.addFormset = function(prefix) {
      const formsetContainer = document.querySelectorAll(`.${prefix}`);
      const totalForms = document.querySelector(`#id_${prefix}-TOTAL_FORMS`);
      const formNum = parseInt(totalForms.value);
      const newForm = formsetContainer[0].cloneNode(true);
      newForm.innerHTML = newForm.innerHTML.replace(new RegExp(`${prefix}-\\d+`, 'g'), `${prefix}-${formNum}`);
      newForm.querySelectorAll('input, select').forEach(input => {
        input.value = '';
        input.name = input.name.replace(new RegExp(`${prefix}-\\d+`, 'g'), `${prefix}-${formNum}`);
        input.id = input.id.replace(new RegExp(`${prefix}-\\d+`, 'g'), `${prefix}-${formNum}`);
      });
      formsetContainer[formsetContainer.length - 1].after(newForm);
      totalForms.value = formNum + 1;
    };
  });