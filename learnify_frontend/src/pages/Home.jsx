import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";

const LEVELS = { beginner: "مبتدئ", intermediate: "متوسط", advanced: "متقدم" };

export default function Home() {
  const { username } = useAuth();
  const [tracks, setTracks] = useState([]);
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // الفلاتر
  const [selectedTrack, setSelectedTrack] = useState(null); // null = الكل
  const [query, setQuery] = useState("");
  const [level, setLevel] = useState("");
  const [price, setPrice] = useState(""); // "" أو "free" أو "paid"

  useEffect(() => {
    async function load() {
      try {
        const [tracksData, coursesData] = await Promise.all([
          api("/api/tracks/", { auth: false }),
          api("/api/courses/", { auth: false }),
        ]);
        setTracks(tracksData);
        setCourses(coursesData);
      } catch {
        setError("تعذر تحميل الكورسات.");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  function clearFilters() {
    setSelectedTrack(null);
    setQuery("");
    setLevel("");
    setPrice("");
  }

  if (loading) {
    return (
      <div className="grid">
        {[1, 2, 3, 4, 5, 6].map((n) => (
          <div key={n} className="card skeleton" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="empty">
        <p className="error">{error}</p>
        <button className="primary" onClick={() => window.location.reload()}>
          حاول مرة أخرى
        </button>
      </div>
    );
  }

  // نمرّ على كل كورس ونسأل: هل يطابق كل الفلاتر؟
  const text = query.trim().toLowerCase();
  const visibleCourses = courses.filter((c) => {
    if (selectedTrack && !c.tracks.some((t) => t.id === selectedTrack)) return false;
    if (level && c.level !== level) return false;
    if (price === "free" && Number(c.price) !== 0) return false;
    if (price === "paid" && Number(c.price) === 0) return false;
    if (text && !`${c.title} ${c.description}`.toLowerCase().includes(text)) return false;
    return true;
  });

  return (
    <div>
      {!username && (
        <section className="hero">
          <div>
            <h1>اختر مسارك وتعلّم درسًا بعد درس</h1>
            <p>
              كورسات منظمة في مسارات واضحة. سجّل في الكورسات المجانية وتابع تقدمك من حيث توقفت.
            </p>
            <Link to="/register" className="primary">أنشئ حسابًا مجانيًا</Link>
            <a href="#courses" className="hero-link">تصفّح الكورسات</a>
          </div>
          <ol className="path">
            <li className="next"><strong>اختر مسارًا</strong> يناسب هدفك</li>
            <li><strong>سجّل</strong> في كورس</li>
            <li><strong>أنهِ الدروس</strong> وتابع تقدمك</li>
          </ol>
        </section>
      )}

      <section id="courses">
        {username ? <h1>الكورسات</h1> : <h2>الكورسات</h2>}

        {/* البحث والفلاتر */}
        <div className="toolbar">
          <input
            type="search"
            placeholder="ابحث عن كورس..."
            aria-label="بحث عن كورس"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <select value={level} onChange={(e) => setLevel(e.target.value)} aria-label="المستوى">
            <option value="">كل المستويات</option>
            <option value="beginner">مبتدئ</option>
            <option value="intermediate">متوسط</option>
            <option value="advanced">متقدم</option>
          </select>
          <select value={price} onChange={(e) => setPrice(e.target.value)} aria-label="السعر">
            <option value="">مجاني ومدفوع</option>
            <option value="free">مجاني</option>
            <option value="paid">مدفوع</option>
          </select>
        </div>

        {tracks.length > 0 && (
          <div className="filters">
            <button
              className={selectedTrack === null ? "active" : ""}
              onClick={() => setSelectedTrack(null)}
            >
              الكل
            </button>
            {tracks.map((track) => (
              <button
                key={track.id}
                className={selectedTrack === track.id ? "active" : ""}
                onClick={() => setSelectedTrack(track.id)}
              >
                {track.title}
              </button>
            ))}
          </div>
        )}

        {visibleCourses.length === 0 && (
          <div className="empty">
            {courses.length === 0 ? (
              <p>لم تُضَف كورسات بعد. عد قريبًا.</p>
            ) : (
              <>
                <p>لا توجد كورسات تطابق بحثك.</p>
                <button className="primary" onClick={clearFilters}>
                  إزالة الفلاتر
                </button>
              </>
            )}
          </div>
        )}

        <div className="grid">
          {visibleCourses.map((course) => (
            <Link key={course.id} to={`/courses/${course.id}`} className="card">
              {course.icon ? (
                <img src={course.icon} alt={course.title} />
              ) : (
                <div className="card-placeholder">{course.title.charAt(0)}</div>
              )}
              <h3>{course.title}</h3>
              <p>{LEVELS[course.level] || ""}</p>
              <strong>{Number(course.price) === 0 ? "مجاني" : `${course.price} جنيه`}</strong>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}