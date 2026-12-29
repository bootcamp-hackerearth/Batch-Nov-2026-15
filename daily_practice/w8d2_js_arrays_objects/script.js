// W8D2 Guided Lab (S3-T35): Destructuring, spread merge, filter/map/reduce,
// find/sort, and optional chaining (?.) + nullish coalescing (??).

const PASS_MARK = 60;

// 1. Destructure and merge student objects
const baseStudent = { id: "S01", name: "Ananya", pod: "Pod 15", track: "Python" };
const profilePatch = { track: "Python Full-Stack", city: "Noida" };
const mergedStudent = { ...baseStudent, ...profilePatch };
const { id: stuId, name: stuName, track } = mergedStudent;

// 2. Sample dataset with intentionally missing grades to test ?. and ??
const students = [
  { id: "S01", name: "Ananya", grades: { html: 88, css: 92, js: 85 } },
  { id: "S02", name: "Bharath", grades: { html: 72, css: 68 } },          // missing js
  { id: "S03", name: "Chitra", grades: { html: 54, css: 48, js: 51 } },
  { id: "S04", name: "Deepak", grades: { html: 95, css: 91, js: 94 } },
  { id: "S05", name: "Esha", grades: null },                               // missing grades object
];

// map() + ?. + ??
const enriched = students.map((student) => {
  const html = student.grades?.html ?? 0;
  const css = student.grades?.css ?? 0;
  const js = student.grades?.js ?? 0;
  const avg = (html + css + js) / 3;
  const missingFlag =
    student.grades == null ||
    student.grades?.html == null ||
    student.grades?.css == null ||
    student.grades?.js == null;
  return { ...student, html, css, js, avg, passed: avg >= PASS_MARK, missingFlag };
});

// filter() + reduce()
const passedStudents = enriched.filter((s) => s.passed);
const passRate = (passedStudents.length / enriched.length) * 100;
const classAvg = enriched.reduce((sum, s) => sum + s.avg, 0) / enriched.length;

// Non-mutating sort() + find()
const ranked = [...enriched].sort((a, b) => b.avg - a.avg);
const topStudent = ranked[0];
const firstWithMissing = enriched.find((s) => s.missingFlag);

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("mergedOut").textContent =
    `Merged: ${JSON.stringify(mergedStudent, null, 2)}\nDestructured -> id=${stuId}, name=${stuName}, track=${track}`;

  document.getElementById("kpiPassRate").textContent = `${passRate.toFixed(1)}% (${passedStudents.length}/${enriched.length})`;
  document.getElementById("kpiClassAvg").textContent = classAvg.toFixed(1);
  document.getElementById("kpiTop").textContent = `${topStudent.name} (${topStudent.avg.toFixed(1)})`;
  document.getElementById("kpiMissing").textContent = firstWithMissing?.name ?? "None";

  const tbody = document.getElementById("studentsBody");
  tbody.innerHTML = "";
  ranked.forEach((s) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="mono">${s.id}</td>
      <td>${s.name}</td>
      <td class="mono">${s.html}${s.grades?.html == null ? " (?? 0)" : ""}</td>
      <td class="mono">${s.css}${s.grades?.css == null ? " (?? 0)" : ""}</td>
      <td class="mono">${s.js}${s.grades?.js == null ? " (?? 0)" : ""}</td>
      <td class="mono"><strong>${s.avg.toFixed(1)}</strong></td>
      <td><span class="pill ${s.passed ? "pill-pass" : "pill-fail"}">${s.passed ? "PASS" : "FAIL"}</span></td>
    `;
    tbody.appendChild(tr);
  });
});