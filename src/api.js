import axios from "axios";
import { redirect } from "react-router";

const api = axios.create({ baseUrl: "http://127.0.0.1:5001" });
function saveTokens(data) {
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("refresh_token", data.refresh_token);
}
export function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  localStorage.replace("/");
}

function showError(error) {
  const data = error.response?.data;
  const message = data?.message || data?.msg || error.message;
  alert(message);
}

export async function auth({ request }) {
  const form = await request.formData();
  const intent = form.get("intent");
  form.delete("intent");

  try {
    if (intent === "register") {
      await api.post("/register", form);
    }

    // После регистрации сразу входим с тем же логином и паролем.
    const { data } = await api.post("/login", form);
    saveTokens(data);
    return redirect("/blogs");
  } catch (error) {
    showError(error);
    return null;
  }
}
