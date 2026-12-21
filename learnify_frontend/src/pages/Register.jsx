import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function Register() {
  const { login } = useAuth();
  const navigate = useNavigate();

  // كل حقول النموذج في كائن واحد
  const [form, setForm] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    education_level: "",
  });
  const [error, setError] = useState("");

  // تحديث الحقل الذي كتب فيه المستخدم (حسب اسمه name)
  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    try {
      await api("/api/register/", { method: "POST", body: form, auth: false });
      // بعد إنشاء الحساب ندخله مباشرة
      await login(form.username, form.password);
      navigate("/");
    } catch (err) {
      // السيرفر يرجع أخطاء مثل { username: ["..."], password: ["..."] }
      const messages = err.data ? Object.values(err.data).flat().join(" - ") : "حدث خطأ، حاول مرة أخرى";
      setError(messages);
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <h2>حساب جديد</h2>
      {error && <p className="error">{error}</p>}

      <input name="username" placeholder="اسم المستخدم" value={form.username} onChange={handleChange} />
      <input name="email" type="email" placeholder="البريد الإلكتروني" value={form.email} onChange={handleChange} />
      <input name="first_name" placeholder="الاسم الأول" value={form.first_name} onChange={handleChange} />
      <input name="last_name" placeholder="اسم العائلة" value={form.last_name} onChange={handleChange} />
      <input name="password" type="password" placeholder="كلمة المرور" value={form.password} onChange={handleChange} />

      <select name="education_level" value={form.education_level} onChange={handleChange}>
        <option value="">المستوى التعليمي (اختياري)</option>
        <option value="high_school">ثانوية</option>
        <option value="diploma">دبلوم</option>
        <option value="bachelors">بكالوريوس</option>
        <option value="masters">ماجستير</option>
        <option value="phd">دكتوراه</option>
        <option value="other">أخرى</option>
      </select>

      <button type="submit">إنشاء الحساب</button>
      <p>لديك حساب؟ <Link to="/login">سجّل الدخول</Link></p>
    </form>
  );
}