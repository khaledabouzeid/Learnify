import { useState, useEffect } from "react";
import { Routes, Route, Link } from "react-router-dom";
import { useAuth } from "./AuthContext";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import CourseDetail from "./pages/CourseDetail";
import LessonPage from "./pages/LessonPage";
import MyCourses from "./pages/MyCourses";
import Profile from "./pages/Profile";
import InstructorGate from "./pages/InstructorGate";
import Teach from "./pages/Teach";
import CourseForm from "./pages/CourseForm";
import CourseManage from "./pages/CourseManage";
import LessonForm from "./pages/LessonForm";

export default function App() {
  const { username, logout } = useAuth();
    // يغلّف صفحة المدرّس بالتحقق من الصلاحية
  const teach = (render) => <InstructorGate>{render}</InstructorGate>;

  // الوضع الحالي: نبدأ من القيمة التي وضعها سكربت index.html
  const [theme, setTheme] = useState(document.documentElement.getAttribute("data-theme") || "light");

  // عند التبديل: نطبّق الوضع ونحفظه
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
  }, [theme]);

  return (
    <>
      {/* الشريط العلوي */}
      <nav className="navbar">
        <Link to="/" className="brand">
          {/* شعار صغير: طريق متعرّج بنقطتين */}
          <svg width="26" height="26" viewBox="0 0 64 64" aria-hidden="true">
            <path d="M20 46 C20 30, 44 36, 44 18" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" />
            <circle cx="20" cy="46" r="6" fill="#f2b134" />
            <circle cx="44" cy="18" r="6" fill="#fff" />
          </svg>
          مسار
        </Link>

        <div>
          {username ? (
            <>
              <Link to="/my-courses">كورساتي</Link>
              <Link to="/teach">التدريس</Link>
              <Link to="/profile">حسابي</Link>
              <span>أهلًا {username}</span>
              <button onClick={logout}>خروج</button>
            </>
          ) : (
            <>
              <Link to="/login">دخول</Link>
              <Link to="/register">حساب جديد</Link>
            </>
          )}
          <button onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "الوضع الفاتح" : "الوضع الداكن"}
          </button>
        </div>
      </nav>

      {/* كل رابط يعرض صفحة */}
      <main className="container">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/courses/:id" element={<CourseDetail />} />
          <Route path="/lessons/:id" element={<LessonPage />} />
          <Route path="/my-courses" element={<MyCourses />} />
                    <Route path="/teach" element={teach((profile) => <Teach profile={profile} />)} />
          <Route path="/teach/courses/new" element={teach(() => <CourseForm />)} />
          <Route path="/teach/courses/:id" element={teach(() => <CourseManage />)} />
          <Route path="/teach/courses/:id/edit" element={teach(() => <CourseForm />)} />
          <Route path="/teach/modules/:moduleId/lessons/new" element={teach(() => <LessonForm />)} />
          <Route path="/teach/lessons/:id/edit" element={teach(() => <LessonForm />)} />
          {/* أي رابط غير معروف */}
          <Route
            path="*"
            element={
              <div className="empty">
                <p>هذه الصفحة غير موجودة.</p>
                <Link to="/" className="primary">العودة للرئيسية</Link>
              </div>
            }
          />
          <Route path="/profile" element={<Profile />} />
        </Routes>
      </main>
    </>
  );
}