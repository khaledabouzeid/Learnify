import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

// ترجمة قيم المستوى القادمة من السيرفر
const LEVELS = { beginner: "مبتدئ", intermediate: "متوسط", advanced: "متقدم" };

export default function Home() {
  const { username } = useAuth();
  const [tracks, setTracks] = useState([]);
  const [courses, setCourses] = useState([]);
  const [selectedTrack, setSelectedTrack] = useState(null); // null = الكل
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // عند فتح الصفحة: نجلب التراكات والكورسات معًا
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
        setError("تعذر تحميل الكورسات.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  // أثناء التحميل: بطاقات رمادية بدل نص "جاري التحميل"
  if (loading) {
    return (
      <div className="grid">
        {[1, 2, 3, 4, 5, 6].map((n) => (
          <div key={n} className="card skeleton" />
        ))}
      </div>
    );
  }

  // عند الخطأ: رسالة مع زر إعادة المحاولة
  if (error) {
    return (
      <div className="empty">
        <p className="error">{error}</p>
        <button className="primary" onClick={() => window.location.reload()}>
          حاول مرة أخرى
        </button>
      </div>
    );
  }

  // الكورسات التي سنعرضها: الكل، أو التابعة للمسار المختار
  const visibleCourses = selectedTrack
    ? courses.filter((c) => c.tracks.some((t) => t.id === selectedTrack))
    : courses;

  return (
    <div>
      {/* مقدمة تظهر للزائر غير المسجّل فقط */}
      {!username && (
        <section className="hero">
          <div>
            <h1>اختر مسارك وتعلّم درسًا بعد درس</h1>
            <p>
              كورسات منظمة في مسارات واضحة. سجّل في الكورسات المجانية وتابع تقدمك من حيث توقفت.
            </p>
            <Link to="/register" className="primary">أنشئ حسابًا مجانيًا</Link>
            <a href="#courses" className="hero-link">تصفّح الكورسات</a>
          </div>

          {/* الخطوات الثلاث بنفس شكل مسار الدروس */}
          <ol className="path">
            <li className="next"><strong>اختر مسارًا</strong> يناسب هدفك</li>
            <li><strong>سجّل</strong> في كورس</li>
            <li><strong>أنهِ الدروس</strong> وتابع تقدمك</li>
          </ol>
        </section>
      )}

      <section id="courses">
        {username ? <h1>الكورسات</h1> : <h2>الكورسات</h2>}

        {/* أزرار المسارات للتصفية */}
        {tracks.length > 0 && (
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
        )}

        {/* حالة الفراغ: نشرح ماذا يفعل المستخدم */}
        {visibleCourses.length === 0 && (
          <div className="empty">
            {selectedTrack ? (
              <>
                <p>لا توجد كورسات في هذا المسار بعد.</p>
                <button className="primary" onClick={() => setSelectedTrack(null)}>
                  اعرض كل الكورسات
                </button>
              </>
            ) : (
              <p>لم تُضَف كورسات بعد. عد قريبًا.</p>
            )}
          </div>
        )}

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
      </section>
    </div>
  );
}