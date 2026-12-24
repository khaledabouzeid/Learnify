import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";

export default function LessonPage() {
  const { id } = useParams(); // رقم الدرس من الرابط
  const navigate = useNavigate();

  const [lesson, setLesson] = useState(null);
  const [finished, setFinished] = useState(false);
  const [canTrack, setCanTrack] = useState(false); // المسجّل فقط يتتبع تقدمه
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      // 1) جلب الدرس نفسه (للمسجّلين ومدرّسي الكورس فقط)
      try {
        setLesson(await api(`/api/lessons/${id}/`));
      } catch (err) {
        if (err.status === 401) setError("سجّل الدخول أولًا");
        else if (err.status === 403) setError("هذا الدرس للمسجّلين في الكورس فقط");
        else setError("تعذر تحميل الدرس");
        return;
      }

      // 2) هل أنهى المستخدم الدرس؟ (يفشل للمدرّس لأنه غير مسجّل، وهذا طبيعي)
      try {
        const state = await api(`/api/lessons/${id}/progress/`);
        setFinished(state.is_finished);
        setCanTrack(true);
      } catch {
        setCanTrack(false);
      }
    }
    load();
  }, [id]);

  async function handleFinish() {
    try {
      await api(`/api/lessons/${id}/progress/`, { method: "POST" });
      setFinished(true);
    } catch {
      setError("تعذر حفظ التقدم، حاول مرة أخرى");
    }
  }

  if (error) return <p className="error">{error}</p>;
  if (!lesson) return <p>جاري التحميل...</p>;

  return (
    <div className="course-page">
      <button className="back" onClick={() => navigate(-1)}>→ رجوع</button>
      <h1>{lesson.title}</h1>

      {/* رابط الفيديو إن وُجد */}
      {lesson.video_url && (
        <p>
          <a href={lesson.video_url} target="_blank" rel="noreferrer">
            ▶ مشاهدة الفيديو
          </a>
        </p>
      )}

      {/* نص الدرس: pre-wrap يحافظ على الأسطر كما كُتبت */}
      <div className="lesson-content">{lesson.content}</div>

      {canTrack &&
        (finished ? (
          <p className="done">✓ أنهيت هذا الدرس</p>
        ) : (
          <button className="primary" onClick={handleFinish}>
            أنهيت الدرس
          </button>
        ))}
    </div>
  );
}