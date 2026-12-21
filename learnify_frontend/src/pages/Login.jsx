import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault(); // منع إعادة تحميل الصفحة
    setError("");
    try {
      await login(username, password);
      navigate("/"); // الذهاب للرئيسية بعد النجاح
    } catch {
      setError("اسم المستخدم أو كلمة المرور غير صحيحة");
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <h2>تسجيل الدخول</h2>
      {error && <p className="error">{error}</p>}

      <input
        placeholder="اسم المستخدم"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
      />
      <input
        type="password"
        placeholder="كلمة المرور"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
      />
      <button type="submit">دخول</button>
      <p>ليس لديك حساب؟ <Link to="/register">أنشئ حسابًا</Link></p>
    </form>
  );
}