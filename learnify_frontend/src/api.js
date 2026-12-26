// عنوان السيرفر من ملف .env
const API_URL = import.meta.env.VITE_API_URL;

// حفظ التوكنات في المتصفح
export function saveTokens({ access, refresh }) {
  localStorage.setItem("access", access);
  localStorage.setItem("refresh", refresh);
}

export function clearTokens() {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
}

// عند انتهاء صلاحية access (30 دقيقة) نطلب واحدًا جديدًا بواسطة refresh
async function refreshAccess() {
  const refresh = localStorage.getItem("refresh");
  if (!refresh) return false;

  const res = await fetch(`${API_URL}/api/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });
  if (!res.ok) return false;

  const data = await res.json();
  localStorage.setItem("access", data.access);
  return true;
}

// الدالة التي نستخدمها لكل الطلبات
// auth: false تعني لا ترسل التوكن (للتسجيل وتسجيل الدخول)
export async function api(path, { method = "GET", body, auth = true } = {}) {
    // FormData (رفع ملف) يرسله المتصفح كما هو، والباقي نحوله إلى JSON
  const isForm = body instanceof FormData;

  async function send() {
    const headers = {};
    if (body && !isForm) headers["Content-Type"] = "application/json";
    const token = localStorage.getItem("access");
    if (auth && token) headers.Authorization = `Bearer ${token}`;

    return fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: !body ? undefined : isForm ? body : JSON.stringify(body),
    });
  }

  let res = await send();

  // إن انتهى التوكن: جدّده ثم أعد المحاولة مرة واحدة
    // إن انتهى التوكن: جدّده ثم أعد المحاولة مرة واحدة
  if (res.status === 401 && auth) {
    if (await refreshAccess()) {
      res = await send();
    } else if (localStorage.getItem("access")) {
      // التجديد فشل: بيانات الدخول المحفوظة لم تعد صالحة، فنمسحها ونعيد المستخدم للدخول
      clearTokens();
      localStorage.removeItem("username");
      window.location.href = "/login";
    }
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);

  // عند الخطأ نرمي كائنًا فيه رقم الحالة ورسالة السيرفر
    // عند الخطأ نرمي كائنًا فيه رقم الحالة ورسالة السيرفر
  if (!res.ok) throw { status: res.status, data };

  // الرد الناجح يجب أن يكون JSON، وإلا فالعنوان خاطئ غالبًا (مثل VITE_API_URL غير مضبوط)
  if (res.status !== 204 && data === null) throw { status: res.status, data: null };

  return data;
}