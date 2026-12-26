// حقل نموذج: العنوان، ثم خانة الإدخال، ثم رسالة الخطأ الخاصة بهذا الحقل
export default function Field({ label, error, children }) {
  return (
    <label>
      {label}
      {children}
      {error && <span className="field-error">{error.join(" ")}</span>}
    </label>
  );
}