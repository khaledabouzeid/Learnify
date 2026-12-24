import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function CourseDetail() {
  const { id } = useParams(); // رقم الكورس من الرابط
  const { username } = useAuth();
  const navigate = useNavigate();

  const [course, setCourse] = useState(null);
  const [modules, setModules] = useState([]); // الوحدات مع دروسها (للمسجّلين فقط)
  const [enrolled, setEnrolled] = useState(false);
  const [progress, setProgress] = useState(null);
  const [done, setDone] = useState([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [refresh, setRefresh] = useState(0); // نزيده لإعادة تحميل الصفحة

  useEffect(() => {
    async function load() {
      try {
        // بيانات الكورس متاحة للجميع
        const courseData = await api(`/api/courses/${id}/`, { auth: false });
        setCourse(courseData);

        // إن كان المستخدم مسجّلًا: هل هو مسجّل في هذا الكورس؟
        if (username) {
          const mine = await api("/api/my-courses/");
          const isEnrolled = mine.some((e) => e.course.id === Number(id));
          setEnrolled(isEnrolled);

          // المسجّلون فقط يستطيعون رؤية الدروس والتقدم
        if (isEnrolled) {
          setModules(await api(`/api/courses/${id}/modules/`));
          setProgress(await api(`/api/courses/${id}/progress/`));
          try {
              setDone(await api(`/api/courses/${id}/completed-lessons/`));
            } catch {
              setDone([]); // لو فشل فقط لا تظهر العلامات، ولا نعرض خطأ للمستخدم
            }
          }
        }
      } catch (err) {
        setMessage(err.status === 404 ? "الكورس غير موجود" : "تعذر تحميل الكورس");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id, username, refresh]);

  async function handleEnroll() {
    // غير المسجّل يذهب لصفحة الدخول أولًا
    if (!username) {
      navigate("/login");
      return;
    }
    try {
      await api(`/api/courses/${id}/enroll/`, { method: "POST" });
      setRefresh(refresh + 1); // نعيد التحميل فتظهر الدروس
    } catch (err) {
      if (err.status === 402) {
        setMessage("هذا الكورس مدفوع، والدفع غير متاح حاليًا");
      } else {
        setMessage("تعذر التسجيل، حاول مرة أخرى");
      }
    }
  }

  if (loading) return <p>جاري التحميل...</p>;
  if (!course) return <p className="error">{message}</p>;

  const isFree = Number(course.price) === 0;
    // كل الدروس بالترتيب، وأول درس لم يُنهَ بعد
  const allLessons = modules.flatMap((m) => m.lessons);
  const nextLesson = allLessons.find((l) => !done.includes(l.id));

  return (
    <div className="course-page">
      <h1>{course.title}</h1>
      <p>{course.description}</p>

      <p>
        <strong>السعر:</strong> {isFree ? "مجاني" : `${course.price} جنيه`}
      </p>

      {/* المدرّسون */}
      {course.instructors.length > 0 && (
        <p>
          <strong>المدرّس:</strong>{" "}
          {course.instructors
            .map((i) => `${i.user.first_name} ${i.user.last_name}`.trim() || i.user.username)
            .join("، ")}
        </p>
      )}

      {message && <p className="error">{message}</p>}

      {/* زر التسجيل أو شريط التقدم */}
      {enrolled ? (
        progress && (
          <div>
            <p>تقدمك: {progress.done} من {progress.total} ({progress.percent}%)</p>
            <div className="bar">
              <div className="bar-fill" style={{ width: `${progress.percent}%` }} />
            </div>

            {/* زر المتابعة من آخر نقطة */}
            {nextLesson && (
              <Link to={`/lessons/${nextLesson.id}`} className="primary">
                {done.length === 0 ? "ابدأ الكورس" : "تابع من حيث توقفت"}
              </Link>
            )}
            {!nextLesson && allLessons.length > 0 && (
              <p className="done">✓ أنهيت كل دروس الكورس</p>
            )}
          </div>
        )
      ) : (
        <button className="primary" onClick={handleEnroll}>
          سجّل في الكورس
        </button>
      )}

      <h2>محتوى الكورس</h2>

      {enrolled ? (
        // المسجّل: وحدات ودروس قابلة للفتح
          modules.map((m) => (
          <div key={m.id} className="module">
            <h3>{m.title}</h3>
            <ul className="path">
              {m.lessons.map((lesson) => {
                const isDone = done.includes(lesson.id);
                const isNext = nextLesson && lesson.id === nextLesson.id;
                return (
                  <li key={lesson.id} className={isDone ? "done" : isNext ? "next" : ""}>
                    <Link to={`/lessons/${lesson.id}`}>{lesson.title}</Link>
                    {isNext && <span className="badge">التالي</span>}
                  </li>
                );
              })}
            </ul>
          </div>
        ))
      ) : (
        // غير المسجّل: عناوين الوحدات فقط
        <>
          <ul>
            {course.modules.map((m) => (
              <li key={m.id}>{m.title}</li>
            ))}
          </ul>
          <p>سجّل في الكورس لتفتح الدروس.</p>
        </>
      )}
    </div>
  );
}