import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";
import Field from "../Field";

const MAX_AVATAR = 2 * 1024 * 1024; // 2 ميجابايت

// نصوص حالة طلب المدرّس
const STATUS_TEXT = {
  pending: "طلبك قيد المراجعة، وسيُفعَّل حسابك كمدرّس عند الموافقة عليه.",
  approved: "أنت مدرّس معتمد.",
  rejected: "تم رفض طلبك.",
};
const DEGREES = { bachelors: "بكالوريوس", masters: "ماجستير", phd: "دكتوراه" };

export default function Profile() {
  const { username } = useAuth();

  const [me, setMe] = useState(null); // بيانات المستخدم من السيرفر
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    bio: "",
    phone_number: "",
    education_level: "",
  });
  const [avatarFile, setAvatarFile] = useState(null); // الصورة المختارة (لم تُرفع بعد)
  const [preview, setPreview] = useState(""); // معاينة الصورة المختارة
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState(""); // رسالة النجاح
  const [saving, setSaving] = useState(false);
  const [loadError, setLoadError] = useState("");
  const [refresh, setRefresh] = useState(0); // نزيده لإعادة تحميل البيانات

  // طلب المدرّس
  const [inst, setInst] = useState({ degree: "", specialization: "" });
  const [instErrors, setInstErrors] = useState({});
  const [requesting, setRequesting] = useState(false);

  // جلب بيانات المستخدم عند فتح الصفحة وبعد كل حفظ
  useEffect(() => {
    if (!username) return;
    async function load() {
      try {
        const data = await api("/api/users/me/");
        setMe(data);
        setForm({
          first_name: data.first_name || "",
          last_name: data.last_name || "",
          email: data.email || "",
          bio: data.bio || "",
          phone_number: data.phone_number || "",
          education_level: data.student_profile ? data.student_profile.education_level : "",
        });
      } catch {
        setLoadError("تعذر تحميل بياناتك");
      }
    }
    load();
  }, [username, refresh]);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  // عند اختيار صورة: نتحقق من حجمها ونعرض معاينة
  function handleAvatar(e) {
    const file = e.target.files[0];
    if (!file) return;
    if (file.size > MAX_AVATAR) {
      setErrors({ avatar: ["حجم الصورة يجب ألا يتجاوز 2 ميجابايت"] });
      e.target.value = "";
      return;
    }
    setErrors({});
    setAvatarFile(file);
    setPreview(URL.createObjectURL(file));
  }

  async function handleSave(e) {
    e.preventDefault();
    setErrors({});
    setMessage("");
    setSaving(true);
    try {
      // نرسل البيانات كـ FormData لأن الصورة ملف
      const data = new FormData();
      data.append("first_name", form.first_name);
      data.append("last_name", form.last_name);
      data.append("email", form.email);
      data.append("bio", form.bio);
      data.append("phone_number", form.phone_number);
      if (avatarFile) data.append("avatar", avatarFile);
      await api("/api/users/me/", { method: "PATCH", body: data });

      // المستوى التعليمي محفوظ في ملف الطالب، فله طلب منفصل
      if (me.student_profile && form.education_level !== me.student_profile.education_level) {
        await api(`/api/users/${me.id}/studentprofile/`, {
          method: "PATCH",
          body: { education_level: form.education_level },
        });
      }

      setAvatarFile(null);
      setPreview("");
      setMessage("تم حفظ التغييرات");
      setRefresh(refresh + 1);
    } catch (err) {
      if (err.data && typeof err.data === "object") setErrors(err.data);
      else setErrors({ detail: ["تعذر الحفظ، حاول مرة أخرى"] });
    } finally {
      setSaving(false);
    }
  }

  async function handleRequest(e) {
    e.preventDefault();
    setInstErrors({});
    setRequesting(true);
    try {
      await api("/api/instructor-profile/", { method: "POST", body: inst });
      setRefresh(refresh + 1); // نعيد التحميل فتظهر حالة الطلب
    } catch (err) {
      // الخطأ العام يأتي قائمة، وأخطاء الحقول تأتي كائنًا
      if (Array.isArray(err.data)) setInstErrors({ detail: err.data });
      else if (err.data && typeof err.data === "object") setInstErrors(err.data);
      else setInstErrors({ detail: ["تعذر إرسال الطلب"] });
    } finally {
      setRequesting(false);
    }
  }

  if (!username) {
    return <p><Link to="/login">سجّل الدخول</Link> لتفتح حسابك.</p>;
  }
  if (loadError) return <p className="error">{loadError}</p>;
  if (!me) return <p>جاري التحميل...</p>;

  const shownAvatar = preview || me.avatar;
  const general = [].concat(errors.detail || []).join(" ");
  const instGeneral = [].concat(instErrors.detail || []).join(" ");

  return (
    <div className="profile">
      {/* ===== بيانات الحساب ===== */}
      <form className="form" onSubmit={handleSave}>
        <h2>حسابي</h2>
        <p className="hint">اسم المستخدم: {me.username}</p>
        {general && <p className="error" role="alert">{general}</p>}
        {message && <p className="success" role="status">{message}</p>}

        <div className="avatar-row">
          {shownAvatar ? (
            <img className="avatar" src={shownAvatar} alt="" />
          ) : (
            <div className="avatar avatar-placeholder">
              {(me.first_name || me.username).charAt(0)}
            </div>
          )}
          <Field label="الصورة الشخصية" error={errors.avatar}>
            <input type="file" accept="image/*" onChange={handleAvatar} />
          </Field>
        </div>

        <Field label="الاسم الأول" error={errors.first_name}>
          <input name="first_name" value={form.first_name} onChange={handleChange} />
        </Field>
        <Field label="اسم العائلة" error={errors.last_name}>
          <input name="last_name" value={form.last_name} onChange={handleChange} />
        </Field>
        <Field label="البريد الإلكتروني" error={errors.email}>
          <input name="email" type="email" value={form.email} onChange={handleChange} />
        </Field>
        <Field label="رقم الهاتف" error={errors.phone_number}>
          <input name="phone_number" type="tel" value={form.phone_number} onChange={handleChange} />
        </Field>
        <Field label="نبذة عنك" error={errors.bio}>
          <textarea name="bio" rows="3" value={form.bio} onChange={handleChange} />
        </Field>

        {/* المستوى التعليمي: يظهر لمن لديه ملف طالب */}
        {me.student_profile && (
          <Field label="المستوى التعليمي" error={errors.education_level}>
            <select name="education_level" value={form.education_level} onChange={handleChange}>
              <option value="">اختر</option>
              <option value="high_school">ثانوية</option>
              <option value="diploma">دبلوم</option>
              <option value="bachelors">بكالوريوس</option>
              <option value="masters">ماجستير</option>
              <option value="phd">دكتوراه</option>
              <option value="other">أخرى</option>
            </select>
          </Field>
        )}

        <button type="submit" disabled={saving}>
          {saving ? "جاري الحفظ..." : "حفظ التغييرات"}
        </button>
      </form>

      {/* ===== التدريس في مسار ===== */}
      {me.instructor_profile ? (
        // لديه طلب سابق: نعرض حالته
        <section className="form">
          <h2>التدريس في مسار</h2>
          <p className="status">{STATUS_TEXT[me.instructor_profile.status]}</p>
          <p className="hint">
            الدرجة العلمية: {DEGREES[me.instructor_profile.degree] || "-"}
            {" · "}
            التخصص: {me.instructor_profile.specialization || "-"}
          </p>
        </section>
      ) : (
        // ليس لديه طلب: نموذج الطلب
        <form className="form" onSubmit={handleRequest}>
          <h2>هل تريد التدريس في مسار؟</h2>
          <p className="hint">أرسل طلبك وسنراجعه، وعند الموافقة تستطيع إنشاء الكورسات.</p>
          {instGeneral && <p className="error" role="alert">{instGeneral}</p>}

          <Field label="الدرجة العلمية" error={instErrors.degree}>
            <select
              value={inst.degree}
              onChange={(e) => setInst({ ...inst, degree: e.target.value })}
              required
            >
              <option value="">اختر</option>
              <option value="bachelors">بكالوريوس</option>
              <option value="masters">ماجستير</option>
              <option value="phd">دكتوراه</option>
            </select>
          </Field>
          <Field label="التخصص" error={instErrors.specialization}>
            <input
              value={inst.specialization}
              onChange={(e) => setInst({ ...inst, specialization: e.target.value })}
              required
            />
          </Field>

          <button type="submit" disabled={requesting}>
            {requesting ? "جاري الإرسال..." : "أرسل الطلب"}
          </button>
        </form>
      )}
    </div>
  );
}