import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

const LEVELS = { beginner: "مبتدئ", intermediate: "متوسط", advanced: "متقدم" };

export default function Teach({ profile }) {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const all = await api("/api/courses/", { auth: false });
        // نأخذ الكورسات التي يكون هذا المدرّس أحد مدرّسيها
        setCourses(all.filter((c) => c.instructors.some((i) => i.id === profile.id)));
      } catch {
        setError("تعذر تحميل كورساتك");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [profile.id]);

  if (loading) return <p>جاري التحميل...</p>;
  if (error) return <p className="error">{error}</p>;

  return (
    <div>
      <div className="page-head">
        <h1>كورساتي كمدرّس</h1>
        <Link to="/teach/courses/new" className="primary">+ كورس جديد</Link>
      </div>

      {courses.length === 0 && (
        <div className="empty">
          <p>لم تنشئ أي كورس بعد.</p>
          <Link to="/teach/courses/new" className="primary">أنشئ كورسك الأول</Link>
        </div>
      )}

      {courses.map((c) => (
        <div key={c.id} className="module-box">
          <div className="row">
            <div>
              <h3>{c.title}</h3>
              <p className="hint">
                {LEVELS[c.level] || "بدون مستوى"} · {c.modules.length} وحدات
              </p>
            </div>
            <div className="actions">
              <Link to={`/teach/courses/${c.id}`} className="small">إدارة المحتوى</Link>
              <Link to={`/courses/${c.id}`} className="small ghost">عرض</Link>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}