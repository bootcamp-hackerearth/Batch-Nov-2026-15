// W8D1 Guided Lab (S3-T32): typeof inspector, arrow functions, template literals,
// and JS registration form validation (set a breakpoint inside validateForm() in DevTools).

// 1. Print the typeof each sample value
const sampleValues = [
  { label: '"MFG-CP-03"', value: "MFG-CP-03" },
  { label: "42", value: 42 },
  { label: "98.6", value: 98.6 },
  { label: "true", value: true },
  { label: "undefined", value: undefined },
  { label: "null", value: null },
  { label: '["lot-1", "lot-2"]', value: ["lot-1", "lot-2"] },
  { label: '{ lot_id: "iron-1" }', value: { lot_id: "iron-1" } },
  { label: "() => {}", value: () => {} },
  { label: "100n", value: 100n },
];

const renderTypesTable = () => {
  const tbody = document.getElementById("typesBody");
  tbody.innerHTML = "";

  for (const item of sampleValues) {
    const jsType = typeof item.value;
    const note =
      item.value === null
        ? "Historic JS quirk: null reports 'object'"
        : Array.isArray(item.value)
          ? "Array.isArray() === true"
          : "—";

    console.log(`[typeof] ${item.label} -> ${jsType} (${note})`);

    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${item.label}</td><td>${jsType}</td><td>${note}</td>`;
    tbody.appendChild(tr);
  }
};

// 2. Grade & message helpers using arrow functions + template literals
const computeGrade = (score) => {
  if (score >= 90) return "A+";
  if (score >= 80) return "A";
  if (score >= 70) return "B";
  if (score >= 60) return "C";
  return "Needs Revision";
};

const formatGradeMessage = (name, score) => {
  const grade = computeGrade(score);
  const status = score >= 60 ? "PASS" : "RETRY";
  return `Trainee ${name} scored ${score}/100 — Grade: ${grade} (${status}).`;
};

// 3. JavaScript form validation (great spot to add a Chrome DevTools breakpoint!)
const validateRegistrationForm = ({ fullName, email, scoreRaw }) => {
  const errors = {};
  const cleanName = fullName.trim();
  const cleanEmail = email.trim();
  const scoreNum = Number(scoreRaw);

  if (cleanName.length < 3) {
    errors.fullName = "Full name must be at least 3 characters.";
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleanEmail)) {
    errors.email = "Enter a valid email address (e.g. trainee@ust.com).";
  }
  if (scoreRaw.trim() === "" || Number.isNaN(scoreNum) || scoreNum < 0 || scoreNum > 100) {
    errors.score = "Score must be a number between 0 and 100.";
  }

  return { valid: Object.keys(errors).length === 0, errors, cleanName, scoreNum };
};

document.addEventListener("DOMContentLoaded", () => {
  renderTypesTable();

  const form = document.getElementById("regForm");
  const banner = document.getElementById("resultBanner");

  form.addEventListener("submit", (event) => {
    event.preventDefault();

    const payload = {
      fullName: document.getElementById("fullName").value,
      email: document.getElementById("email").value,
      scoreRaw: document.getElementById("score").value,
    };

    // Place a breakpoint on the next line in DevTools Sources tab to inspect payload & result
    const result = validateRegistrationForm(payload);

    document.getElementById("errName").textContent = result.errors.fullName || "";
    document.getElementById("errEmail").textContent = result.errors.email || "";
    document.getElementById("errScore").textContent = result.errors.score || "";

    if (!result.valid) {
      banner.className = "banner err";
      banner.textContent = "Validation failed — fix highlighted fields and submit again.";
      return;
    }

    banner.className = "banner ok";
    banner.textContent = formatGradeMessage(result.cleanName, result.scoreNum);
  });
});