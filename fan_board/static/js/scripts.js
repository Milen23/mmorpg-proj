/*!
* Start Bootstrap - Bare v5.0.9 (https://startbootstrap.com/template/bare)
* Copyright 2013-2023 Start Bootstrap
* Licensed under MIT (https://github.com/StartBootstrap/startbootstrap-bare/blob/master/LICENSE)
*/
// This file is intentionally blank
// Use this file to add JavaScript to your project
// Функция для прикрепления файла
function attachFile() {
    var modal = new bootstrap.Modal(document.getElementById('fileModal'));
    modal.show();
}

// Функция для добавления файла в форму
function addFileToEditor() {
    var fileInput = document.getElementById('fileInput');
    var description = document.getElementById('fileDescription').value;

    if (fileInput.files.length > 0) {
        var file = fileInput.files[0];
        var fileName = file.name;

        // Создаем скрытое поле для загрузки файла
        var fileUploads = document.getElementById('fileUploads');

        // Добавляем поле для файла
        var fileField = document.createElement('input');
        fileField.type = 'file';
        fileField.name = 'files';
        fileField.style.display = 'none';
        fileField.files = fileInput.files;
        fileUploads.appendChild(fileField);

        // Добавляем поле для описания
        var descField = document.createElement('input');
        descField.type = 'hidden';
        descField.name = 'file_descriptions';
        descField.value = description;
        fileUploads.appendChild(descField);

        // Добавляем информацию о файле в текстовое поле для отображения
        var textarea = document.getElementById('{{ form.content.id_for_label }}');
        var fileHtml = description ?
            `\n[Прикрепленный файл: ${fileName} - ${description}]\n` :
            `\n[Прикрепленный файл: ${fileName}]\n`;

        textarea.value += fileHtml;

        // Обновляем предпросмотр
        updatePreview();

        // Закрываем модальное окно
        var modal = bootstrap.Modal.getInstance(document.getElementById('fileModal'));
        modal.hide();

        // Очищаем поля
        fileInput.value = '';
        document.getElementById('fileDescription').value = '';

        // Показываем сообщение
        alert('Файл "' + fileName + '" будет прикреплен к объявлению после сохранения.');
    }
}