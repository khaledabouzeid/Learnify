import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function MyCourses() {
  const { username } = useAuth();
  const [enrollments, setEnrollments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    // غير المسجّل لا يحتاج طلبًا للسيرفر
    if (!username) {
      setLoading(false);
      return;
    }
    async function load() {
      try {
        setEnrollments(await api("/api/my-courses/"));
      } catch {
        setError("تعذر تحميل كورساتك، حاول مرة أخرى");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [username]);

  if (!username) {
    return (
      <p>
        <Link to="/login">سجّل الدخول</Link> لترى كورساتك.
      </p>
    );
  }
  if (loading) return <p>جاري التحميل...</p>;
  if (error) return <p className="error">{error}</p>;

  return (
    <div>
      <h1>كورساتي</h1>

      {enrollments.length === 0 && (
        <p>
          لم تسجّل في أي كورس بعد. <Link to="/">تصفّح الكورسات</Link>
        </p>
      )}

      <div className="grid">
        {enrollments.map((e) => (
          <Link key={e.id} to={`/courses/${e.course.id}`} className="card">
            {e.course.icon ? (
              <img src={e.course.icon} alt={e.course.title} />
            ) : (
              <div className="card-placeholder">{e.course.title.charAt(0)}</div>
            )}
            <h3>{e.course.title}</h3>

            {/* شريط التقدم: نفس الشكل المستخدم في صفحة الكورس */}
            <div className="bar">
              <div className="bar-fill" style={{ width: `${e.progress.percent}%` }} />
            </div>
            <p>
              {e.progress.done} من {e.progress.total} دروس ({e.progress.percent}%)
            </p>
          </Link>
        ))}
      </div>
    </div>
  );
}