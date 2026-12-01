// Sign in / create account. Every user has a private library that starts with the sample data.

import { clear, h, logoMark } from "../dom.js";
import { t } from "../strings.js";
import { register, signIn } from "../store.js";
import { hasErrors, validateAccount } from "../validation.js";
import { apiErrorsToFields, field, input, showErrors, withBusy } from "../ui/form.js";

export function renderAuth(container, { onSignedIn }) {
  let registering = false;

  function draw() {
    const username = input({ autocomplete: "username", autocapitalize: "none", spellcheck: "false" });
    const password = input({ type: "password", autocomplete: registering ? "new-password" : "current-password" });
    const submit = h("button", { class: "btn btn--primary auth__submit", type: "submit", text: registering ? t.auth.register : t.auth.signIn });
    const form = h("form", { class: "form", novalidate: true },
      field({ name: "username", label: t.auth.username, control: username, hint: registering ? t.auth.usernameHint : null }),
      field({ name: "password", label: t.auth.password, control: password, hint: registering ? t.auth.passwordHint : null }),
      submit);

    const toggle = h("button", { class: "link-button", type: "button", text: registering ? t.auth.toSignInLink : t.auth.toRegisterLink, on: {
      click: () => { registering = !registering; draw(); },
    } });

    clear(container).append(h("div", { class: "auth__card" },
      h("div", { class: "auth__brand" }, logoMark(), h("span", { class: "title", text: t.app.name })),
      h("h1", { text: registering ? t.auth.registerTitle : t.auth.signInTitle }),
      h("p", { class: "auth__lede", text: t.auth.lede }),
      form,
      h("p", { class: "auth__switch" }, `${registering ? t.auth.toSignIn : t.auth.toRegister} `, toggle),
      h("p", { class: "auth__hint", text: t.auth.demo })));

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const values = { username: username.value, password: password.value };
      const errors = validateAccount(values, { registering });
      if (hasErrors(errors)) {
        showErrors(form, errors);
        return;
      }
      await withBusy(submit, async () => {
        try {
          const user = registering
            ? await register(values.username.trim(), values.password)
            : await signIn(values.username.trim(), values.password);
          onSignedIn(user);
        } catch (error) {
          if (error.status === 400) showErrors(form, apiErrorsToFields(error));
          else if (error.status === 409) showErrors(form, { username: error.message });
          else showErrors(form, {}, { alertMessage: error.message });
        }
      });
    });
    username.focus();
  }

  draw();
}
