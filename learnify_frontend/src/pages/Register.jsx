import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

// حقل واحد: عنوانه ثم خانة الإدخال ثم رسالة الخطأ الخاصة به
// (معرَّف خارج Register حتى لا يُعاد إنشاؤه عند كل كتابة)
function Field({ label, error, children }) {
  return (
    <label>
      {label}
      {children}
      {error && <span className="field-error">{error.join(" ")}</span>}
    </label>
  );
}

export default function Register() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    education_level: "",
  });
  const [errors, setErrors] = useState({}); // أخطاء كل حقل من السيرفر
  const [formError, setFormError] = useState(""); // خطأ عام
  const [submitting, setSubmitting] = useState(false);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrors({});
    setFormError("");
    setSubmitting(true);
    try {
      await api("/api/register/", { method: "POST", body: form, auth: false });
      await login(form.username, form.password); // ندخله مباشرة بعد إنشاء الحساب
      navigate("/");
    } catch (err) {
      // السيرفر يرجع مثل { username: ["..."], password: ["..."] }
      if (err.data && typeof err.data === "object") setErrors(err.data);
      else setFormError("حدث خطأ، حاول مرة أخرى");
      setSubmitting(false);
    }
  }

  // رسالة عامة (مثل تجاوز عدد المحاولات المسموحة)
  const general = formError || errors.detail || (errors.non_field_errors || []).join(" ");

  return (
    <form className="form" onSubmit={handleSubmit}>
      <h2>حساب جديد</h2>
      {general && <p className="error" role="alert">{general}</p>}

      <Field label="اسم المستخدم" error={errors.username}>
        <input name="username" value={form.username} onChange={handleChange} autoComplete="username" required />
      </Field>

      <Field label="البريد الإلكتروني (اختياري)" error={errors.email}>
        <input name="email" type="email" value={form.email} onChange={handleChange} autoComplete="email" />
      </Field>

      <Field label="الاسم الأول (اختياري)" error={errors.first_name}>
        <input name="first_name" value={form.first_name} onChange={handleChange} />
      </Field>

      <Field label="اسم العائلة (اختياري)" error={errors.last_name}>
        <input name="last_name" value={form.last_name} onChange={handleChange} />
      </Field>

      <Field label="كلمة المرور" error={errors.password}>
        <input
          name="password"
          type="password"
          value={form.password}
          onChange={handleChange}
          autoComplete="new-password"
          required
        />
        <small className="hint">8 أحرف على الأقل، ولا تكون أرقامًا فقط</small>
      </Field>

      <Field label="المستوى التعليمي (اختياري)" error={errors.education_level}>
        <select name="education_level" value={form.education_level} onChange={handleChange}>
          <option value="">اختر</option>
          <option value="high_school">ثانوية</option>
          <option value="diploma">دبلوم</option>
          <option value="bachelors">بكالوريوس</option>
          <option value="masters">ماجستير</option>
          <option value="phd">دكتوراه</option>
          <option value="other">أخرى</option>
        </select>
      </Field>

      <button type="submit" disabled={submitting}>
        {submitting ? "جاري إنشاء الحساب..." : "إنشاء الحساب"}
      </button>
      <p>لديك حساب؟ <Link to="/login">سجّل الدخول</Link></p>
    </form>
  );
}