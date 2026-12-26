import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";

// تحويل رابط يوتيوب إلى رابط التضمين. نرجع null إن لم يكن الرابط من يوتيوب
function getEmbedUrl(url) {
  try {
    const u = new URL(url);
    let id = null;
    if (u.hostname === "youtu.be") {
      id = u.pathname.slice(1); // youtu.be/ID
    } else if (u.hostname.endsWith("youtube.com")) {
      if (u.pathname === "/watch") id = u.searchParams.get("v"); // watch?v=ID
      else if (u.pathname.startsWith("/embed/")) id = u.pathname.split("/")[2];
    }
    return id ? `https://www.youtube.com/embed/${id}` : null;
  } catch {
    return null; // رابط فارغ أو غير صالح
  }
}

export default function LessonPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [lesson, setLesson] = useState(null);
  const [finished, setFinished] = useState(false);
  const [canTrack, setCanTrack] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        setLesson(await api(`/api/lessons/${id}/`));
      } catch (err) {
        if (err.status === 401) setError("سجّل الدخول أولًا");
        else if (err.status === 403) setError("هذا الدرس للمسجّلين في الكورس فقط");
        else setError("تعذر تحميل الدرس");
        return;
      }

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

  const embedUrl = getEmbedUrl(lesson.video_url);

  return (
    <div className="course-page">
      <button className="back" onClick={() => navigate(-1)}>→ رجوع</button>

      <h1>{lesson.title}</h1>

      {/* فيديو يوتيوب داخل الصفحة */}
      {embedUrl && (
        <div className="video">
          <iframe src={embedUrl} title={lesson.title}  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            referrerPolicy="strict-origin-when-cross-origin"
            allowFullScreen />
        </div>
      )}

      {/* أي رابط آخر يبقى رابطًا عاديًا */}
      {lesson.video_url && !embedUrl && (
        <p>
          <a href={lesson.video_url} target="_blank" rel="noreferrer">
            ▶ مشاهدة الفيديو
          </a>
        </p>
      )}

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