// Small progressive enhancements. The app still works if this file fails to load.
document.addEventListener("DOMContentLoaded", function () {
  // 1. Ask before deleting
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });

  // 2. Re-run the search as soon as a filter dropdown changes
  document.querySelectorAll("select[data-autosubmit]").forEach(function (select) {
    select.addEventListener("change", function () {
      select.form.submit();
    });
  });

  // 3. Friendly client-side checks (the server validates everything again)
  document.querySelectorAll("form[data-validate]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      var firstInvalid = null;
      form.querySelectorAll("input, select").forEach(function (field) {
        var wrapper = field.closest(".field");
        if (!wrapper) return;
        var message = wrapper.querySelector(".js-msg");
        if (message) message.remove();
        wrapper.classList.remove("has-error");

        if (field.type !== "hidden" && !field.checkValidity()) {
          wrapper.classList.add("has-error");
          var p = document.createElement("p");
          p.className = "field-msg js-msg";
          p.textContent = field.validationMessage;
          wrapper.appendChild(p);
          firstInvalid = firstInvalid || field;
        }
      });
      if (firstInvalid) {
        event.preventDefault();
        firstInvalid.focus();
        return;
      }
      // 4. Stop accidental double submits
      var button = form.querySelector("button[type=submit]");
      if (button) {
        button.disabled = true;
        button.textContent = "Saving...";
      }
    });
  });

  // 5. Fade out success messages
  document.querySelectorAll(".flash-success").forEach(function (box) {
    setTimeout(function () { box.style.opacity = "0"; }, 4500);
    setTimeout(function () { box.remove(); }, 5000);
  });
});
