import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

// ترجمة قيم المستوى القادمة من السيرفر
const LEVELS = { beginner: "مبتدئ", intermediate: "متوسط", advanced: "متقدم" };

export default function Home() {
  const [tracks, setTracks] = useState([]);
  const [courses, setCourses] = useState([]);
  const [selectedTrack, setSelectedTrack] = useState(null); // null = الكل
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // عند فتح الصفحة: نجلب التراكات والكورسات معًا
  // auth: false لأن القراءة متاحة للجميع بدون تسجيل دخول
  useEffect(() => {
    async function load() {
      try {
        const [tracksData, coursesData] = await Promise.all([
          api("/api/tracks/", { auth: false }),
          api("/api/courses/", { auth: false }),
        ]);
        setTracks(tracksData);
        setCourses(coursesData);
      } catch {
        setError("تعذر تحميل البيانات، حاول مرة أخرى");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  // الكورسات التي سنعرضها: الكل، أو التابعة للتراك المختار
  const visibleCourses = selectedTrack
    ? courses.filter((c) => c.tracks.some((t) => t.id === selectedTrack))
    : courses;

  if (loading) return <p>جاري التحميل...</p>;
  if (error) return <p className="error">{error}</p>;

  return (
    <div>
      <h1>الكورسات</h1>

      {/* أزرار التراكات للتصفية */}
      <div className="filters">
        <button
          className={selectedTrack === null ? "active" : ""}
          onClick={() => setSelectedTrack(null)}
        >
          الكل
        </button>
        {tracks.map((track) => (
          <button
            key={track.id}
            className={selectedTrack === track.id ? "active" : ""}
            onClick={() => setSelectedTrack(track.id)}
          >
            {track.title}
          </button>
        ))}
      </div>

      {visibleCourses.length === 0 && <p>لا توجد كورسات هنا حاليًا.</p>}

      {/* بطاقات الكورسات */}
      <div className="grid">
        {visibleCourses.map((course) => (
          <Link key={course.id} to={`/courses/${course.id}`} className="card">
            {course.icon ? (
              <img src={course.icon} alt={course.title} />
            ) : (
              <div className="card-placeholder">{course.title.charAt(0)}</div>
            )}
            <h3>{course.title}</h3>
            <p>{LEVELS[course.level] || ""}</p>
            <strong>{Number(course.price) === 0 ? "مجاني" : `${course.price} جنيه`}</strong>
          </Link>
        ))}
      </div>
    </div>
  );
}