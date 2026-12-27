import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { api } from "../api";

export default function CourseManage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [course, setCourse] = useState(null);
  const [modules, setModules] = useState([]);
  const [loadError, setLoadError] = useState("");
  const [error, setError] = useState("");

  const [newModule, setNewModule] = useState(""); // عنوان الوحدة الجديدة
  const [moduleError, setModuleError] = useState("");
  const [editingId, setEditingId] = useState(null); // الوحدة التي نغيّر اسمها
  const [editTitle, setEditTitle] = useState("");
  const [refresh, setRefresh] = useState(0); // نزيده لإعادة التحميل

  useEffect(() => {
    async function load() {
      try {
        setCourse(await api(`/api/courses/${id}/`, { auth: false }));
        setModules(await api(`/api/courses/${id}/modules/`));
      } catch (err) {
        if (err.status === 404) setLoadError("الكورس غير موجود");
        else if (err.status === 403) setLoadError("ليس لديك صلاحية على هذا الكورس");
        else setLoadError("تعذر تحميل الكورس");
      }
    }
    load();
  }, [id, refresh]);

  // ينفّذ عملية ثم يعيد تحميل الصفحة، ويعرض رسالة إن فشلت
  async function run(action) {
    setError("");
    try {
      await action();
      setRefresh((n) => n + 1);
    } catch {
      setError("تعذر تنفيذ العملية، حاول مرة أخرى");
    }
  }

  async function addModule(e) {
    e.preventDefault();
    setModuleError("");
    try {
      await api(`/api/courses/${id}/modules/`, { method: "POST", body: { title: newModule } });
      setNewModule("");
      setRefresh((n) => n + 1);
    } catch (err) {
      setModuleError(err.data && err.data.title ? err.data.title.join(" ") : "تعذر إضافة الوحدة");
    }
  }

  function deleteModule(m) {
    if (!window.confirm(`حذف الوحدة "${m.title}" وكل دروسها؟`)) return;
    run(() => api(`/api/modules/${m.id}/`, { method: "DELETE" }));
  }

  function deleteLesson(lesson) {
    if (!window.confirm(`حذف الدرس "${lesson.title}"؟`)) return;
    run(() => api(`/api/lessons/${lesson.id}/`, { method: "DELETE" }));
  }

  async function deleteCourse() {
    const ok = window.confirm(
      `حذف الكورس "${course.title}" نهائيًا؟ سيُحذف معه كل وحداته ودروسه وتسجيلات الطلاب وتقدمهم، ولا يمكن التراجع.`
    );
    if (!ok) return;
    try {
      await api(`/api/courses/${id}/`, { method: "DELETE" });
      navigate("/teach");
    } catch {
      setError("تعذر حذف الكورس");
    }
  }

  if (loadError) return <p className="error">{loadError}</p>;
  if (!course) return <p>جاري التحميل...</p>;

  return (
    <div>
      <p><Link to="/teach">← كورساتي كمدرّس</Link></p>

      <div className="page-head">
        <h1>{course.title}</h1>
        <div className="actions">
          <Link to={`/teach/courses/${id}/edit`} className="small ghost">تعديل بيانات الكورس</Link>
          <Link to={`/courses/${id}`} className="small ghost">عرض الكورس</Link>
        </div>
      </div>

      {error && <p className="error" role="alert">{error}</p>}

      {modules.length === 0 && (
        <div className="empty"><p>لا توجد وحدات بعد. أضف أول وحدة من الأسفل.</p></div>
      )}

      {modules.map((m) => (
        <div key={m.id} className="module-box">
          {/* اسم الوحدة: عرض أو تعديل */}
          {editingId === m.id ? (
            <div className="inline-form">
              <input
                value={editTitle}
                onChange={(e) => setEditTitle(e.target.value)}
                aria-label="اسم الوحدة"
              />
              <button
                className="small"
                onClick={() =>
                  run(async () => {
                    await api(`/api/modules/${m.id}/`, { method: "PATCH", body: { title: editTitle } });
                    setEditingId(null);
                  })
                }
              >
                حفظ
              </button>
              <button className="small ghost" onClick={() => setEditingId(null)}>إلغاء</button>
            </div>
          ) : (
            <div className="row">
              <h3>{m.title}</h3>
              <div className="actions">
                <button
                  className="small ghost"
                  onClick={() => { setEditingId(m.id); setEditTitle(m.title); }}
                >
                  تغيير الاسم
                </button>
                <button className="small danger" onClick={() => deleteModule(m)}>حذف الوحدة</button>
              </div>
            </div>
          )}

          {/* دروس الوحدة */}
          <ul className="lesson-list">
            {m.lessons.map((lesson) => (
              <li key={lesson.id}>
                <span>{lesson.title}</span>
                <div className="actions">
                  <Link to={`/lessons/${lesson.id}`} className="small ghost">معاينة</Link>
                  <Link to={`/teach/lessons/${lesson.id}/edit`} className="small ghost">تعديل</Link>
                  <button className="small danger" onClick={() => deleteLesson(lesson)}>حذف</button>
                </div>
              </li>
            ))}
          </ul>

          <Link to={`/teach/modules/${m.id}/lessons/new`} className="small">+ إضافة درس</Link>
        </div>
      ))}

      {/* إضافة وحدة */}
      <form className="inline-form" onSubmit={addModule}>
        <input
          placeholder="عنوان وحدة جديدة"
          aria-label="عنوان وحدة جديدة"
          value={newModule}
          onChange={(e) => setNewModule(e.target.value)}
          required
        />
        <button type="submit" className="small">+ إضافة وحدة</button>
      </form>
      {moduleError && <p className="error">{moduleError}</p>}

      {/* حذف الكورس في آخر الصفحة */}
      <div className="danger-zone">
        <button className="small danger" onClick={deleteCourse}>حذف الكورس نهائيًا</button>
      </div>
    </div>
  );
}