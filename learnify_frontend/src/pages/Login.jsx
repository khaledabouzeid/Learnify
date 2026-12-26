import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false); // أثناء انتظار السيرفر

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(username, password);
      navigate("/");
    } catch {
      setError("اسم المستخدم أو كلمة المرور غير صحيحة");
      setSubmitting(false);
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <h2>تسجيل الدخول</h2>
      {error && <p className="error" role="alert">{error}</p>}

      <label>
        اسم المستخدم
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          autoComplete="username"
          required
        />
      </label>

      <label>
        كلمة المرور
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="current-password"
          required
        />
      </label>

      {/* الزر يتعطل أثناء الإرسال حتى لا يُضغط مرتين */}
      <button type="submit" disabled={submitting}>
        {submitting ? "جاري الدخول..." : "دخول"}
      </button>
      <p>ليس لديك حساب؟ <Link to="/register">أنشئ حسابًا</Link></p>
    </form>
  );
}