import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { api } from "../api";
import Field from "../Field";

const MAX_ICON = 2 * 1024 * 1024; // 2 ميجابايت

export default function CourseForm() {
  const { id } = useParams(); // موجود عند التعديل فقط
  const navigate = useNavigate();

  // نحفظ رقم الكورس بعد إنشائه، فإن فشل رفع الصورة لا يُنشأ كورس مكرر عند إعادة الحفظ
  const [courseId, setCourseId] = useState(id || null);
  const [form, setForm] = useState({ title: "", description: "", level: "" });
  const [tracks, setTracks] = useState([]); // كل المسارات المتاحة
  const [selected, setSelected] = useState([]); // أرقام المسارات المختارة
  const [iconFile, setIconFile] = useState(null);
  const [currentIcon, setCurrentIcon] = useState("");
  const [errors, setErrors] = useState({});
  const [loadError, setLoadError] = useState("");
  const [saving, setSaving] = useState(false);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        setTracks(await api("/api/tracks/", { auth: false }));
        if (id) {
          const c = await api(`/api/courses/${id}/`, { auth: false });
          setForm({ title: c.title, description: c.description, level: c.level });
          setSelected(c.tracks.map((t) => t.id));
          setCurrentIcon(c.icon || "");
        }
        setReady(true);
      } catch {
        setLoadError("تعذر تحميل البيانات");
      }
    }
    load();
  }, [id]);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  // اختيار مسار أو إلغاؤه
  function toggleTrack(trackId) {
    setSelected(
      selected.includes(trackId)
        ? selected.filter((t) => t !== trackId)
        : [...selected, trackId]
    );
  }

  function handleIcon(e) {
    const file = e.target.files[0];
    if (!file) return;
    if (file.size > MAX_ICON) {
      setErrors({ icon: ["حجم الصورة يجب ألا يتجاوز 2 ميجابايت"] });
      e.target.value = "";
      return;
    }
    setErrors({});
    setIconFile(file);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setErrors({});
    setSaving(true);
    try {
      // 1) بيانات الكورس (إنشاء أو تعديل)
      const body = { ...form, track_ids: selected };
      const saved = courseId
        ? await api(`/api/courses/${courseId}/`, { method: "PATCH", body })
        : await api("/api/courses/", { method: "POST", body });
      setCourseId(saved.id);

      // 2) الصورة إن اختار المدرّس صورة جديدة
      if (iconFile) {
        const data = new FormData();
        data.append("icon", iconFile);
        await api(`/api/courses/${saved.id}/`, { method: "PATCH", body: data });
      }

      navigate(`/teach/courses/${saved.id}`);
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
      <h2>{id ? "تعديل الكورس" : "كورس جديد"}</h2>
      {general && <p className="error" role="alert">{general}</p>}

      <Field label="عنوان الكورس" error={errors.title}>
        <input name="title" value={form.title} onChange={handleChange} required />
      </Field>

      <Field label="وصف الكورس" error={errors.description}>
        <textarea name="description" rows="4" value={form.description} onChange={handleChange} />
      </Field>

      <Field label="المستوى" error={errors.level}>
        <select name="level" value={form.level} onChange={handleChange}>
          <option value="">غير محدد</option>
          <option value="beginner">مبتدئ</option>
          <option value="intermediate">متوسط</option>
          <option value="advanced">متقدم</option>
        </select>
      </Field>

      {/* المسارات: خانات اختيار */}
      {tracks.length > 0 && (
        <Field label="المسارات" error={errors.track_ids}>
          <div className="checks">
            {tracks.map((t) => (
              <label key={t.id}>
                <input
                  type="checkbox"
                  checked={selected.includes(t.id)}
                  onChange={() => toggleTrack(t.id)}
                />
                {t.title}
              </label>
            ))}
          </div>
        </Field>
      )}

      <Field label="صورة الكورس" error={errors.icon}>
        {currentIcon && !iconFile && <img className="icon-preview" src={currentIcon} alt="" />}
        <input type="file" accept="image/*" onChange={handleIcon} />
      </Field>

      <p className="hint">الكورسات التي تنشئها هنا مجانية حاليًا.</p>

      <button type="submit" disabled={saving}>
        {saving ? "جاري الحفظ..." : "حفظ"}
      </button>
      <Link to={id ? `/teach/courses/${id}` : "/teach"}>إلغاء</Link>
    </form>
  );
}