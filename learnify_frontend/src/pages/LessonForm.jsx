import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { api } from "../api";
import Field from "../Field";

export default function LessonForm() {
  // id: عند تعديل درس موجود، moduleId: عند إضافة درس جديد
  const { id, moduleId } = useParams();
  const navigate = useNavigate();
  const isEdit = Boolean(id);

  const [form, setForm] = useState({ title: "", content: "", video_url: "" });
  const [courseId, setCourseId] = useState(null); // للرجوع لصفحة الكورس بعد الحفظ
  const [errors, setErrors] = useState({});
  const [loadError, setLoadError] = useState("");
  const [saving, setSaving] = useState(false);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        let parentId = moduleId;
        if (isEdit) {
          const lesson = await api(`/api/lessons/${id}/`);
          setForm({ title: lesson.title, content: lesson.content, video_url: lesson.video_url });
          parentId = lesson.module; // الدرس يخبرنا في أي وحدة هو
        }
        // الوحدة تخبرنا بأي كورس هي
        const mod = await api(`/api/modules/${parentId}/`);
        setCourseId(mod.course);
        setReady(true);
      } catch (err) {
        setLoadError(err.status === 403 ? "ليس لديك صلاحية على هذا الدرس" : "تعذر تحميل البيانات");
      }
    }
    load();
  }, [id, moduleId, isEdit]);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrors({});
    setSaving(true);
    try {
      const path = isEdit ? `/api/lessons/${id}/` : `/api/modules/${moduleId}/lessons/`;
      await api(path, { method: isEdit ? "PATCH" : "POST", body: form });
      navigate(`/teach/courses/${courseId}`);
    } catch (err) {
      if (err.data && typeof err.data === "object") setErrors(err.data);
      else setErrors({ detail: ["تعذر الحفظ، حاول مرة أخرى"] });
      setSaving(false);
    }
  }

  if (loadError) return <p className="error">{loadError}</p>;
  if (!ready) return <p>جاري التحميل...</p>;

  const general = [].concat(errors.detail || []).join(" ");

  return (
    <form className="form wide" onSubmit={handleSubmit}>
      <h2>{isEdit ? "تعديل الدرس" : "درس جديد"}</h2>
      {general && <p className="error" role="alert">{general}</p>}

      <Field label="عنوان الدرس" error={errors.title}>
        <input name="title" value={form.title} onChange={handleChange} required />
      </Field>

      <Field label="رابط الفيديو (اختياري)" error={errors.video_url}>
        <input name="video_url" type="url" value={form.video_url} onChange={handleChange} />
        <small className="hint">رابط يوتيوب يظهر مشغّلًا داخل الدرس، وأي رابط آخر يظهر كرابط عادي.</small>
      </Field>

      <Field label="نص الدرس" error={errors.content}>
        <textarea name="content" rows="12" value={form.content} onChange={handleChange} />
        <small className="hint">تُحفظ الأسطر كما كتبتها.</small>
      </Field>

      <button type="submit" disabled={saving}>
        {saving ? "جاري الحفظ..." : "حفظ"}
      </button>
      <Link to={`/teach/courses/${courseId}`}>إلغاء</Link>
    </form>
  );
}