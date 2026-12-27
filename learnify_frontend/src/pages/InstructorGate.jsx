import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

// يحمي صفحات المدرّس: لا يعرض المحتوى إلا لمدرّس معتمد
export default function InstructorGate({ children }) {
  const { username } = useAuth();
  const [me, setMe] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!username) return;
    api("/api/users/me/")
      .then(setMe)
      .catch(() => setError("تعذر التحقق من حسابك"));
  }, [username]);

  if (!username) {
    return <p><Link to="/login">سجّل الدخول</Link> أولًا.</p>;
  }
  if (error) return <p className="error">{error}</p>;
  if (!me) return <p>جاري التحميل...</p>;

  const profile = me.instructor_profile;

  // ليس لديه طلب مدرّس
  if (!profile) {
    return (
      <div className="empty">
        <p>هذه الصفحة للمدرّسين. أرسل طلبك من صفحة حسابك وسنراجعه.</p>
        <Link to="/profile" className="primary">اذهب إلى حسابي</Link>
      </div>
    );
  }
  if (profile.status === "pending") {
    return <div className="empty"><p>طلبك قيد المراجعة، وستفتح لك هذه الصفحة عند الموافقة عليه.</p></div>;
  }
  if (profile.status === "rejected") {
    return <div className="empty"><p>تم رفض طلب التدريس الخاص بك.</p></div>;
  }

  // مدرّس معتمد: نمرّر ملفه للصفحة
  return children(profile);
}