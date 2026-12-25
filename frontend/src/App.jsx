import { useEffect, useState } from "react";
import "./App.css";

export default function App() {
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("");
  const [history, setHistory] = useState([]);
  const [dragging, setDragging] = useState(false);

  useEffect(() => {
    fetch("/history").then((r) => r.json()).then(setHistory).catch(() => {});
  }, [result]);

  async function upload(file) {
    if (!file) return;
    setPreview(URL.createObjectURL(file));
    setResult(null);
    setStatus("Analyzing your cell...");

    const body = new FormData();
    body.append("file", file);
    try {
      const res = await fetch("/predict", { method: "POST", body });
      if (!res.ok) throw new Error();
      setResult(await res.json());
      setStatus("");
    } catch {
      setStatus("Could not analyze the image. Check that the backend is running.");
    }
  }

  const tone = (r) => (r === "Healthy" ? "good" : "bad");

  return (
    <>
      <header>
        <h1>☀️ SolarSightAI</h1>
        <p>Find defective solar cells from electroluminescence images</p>
      </header>

      <main>
        <label
          className={dragging ? "drop over" : "drop"}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => { e.preventDefault(); setDragging(false); upload(e.dataTransfer.files[0]); }}
        >
          <div className="icon">📤</div>
          <strong>{dragging ? "Drop it here" : "Drag and drop a cell image"}</strong>
          <span>Single EL cell image, PNG or JPG</span>
          <span className="button">Browse files</span>
          <input
            type="file"
            accept="image/*"
            onChange={(e) => { upload(e.target.files[0]); e.target.value = ""; }}
          />
        </label>

        {status && (
          <p className="status">
            {status.startsWith("Analyzing") && <i className="spinner" />}
            {status}
          </p>
        )}

        {preview && (
          <section className="card">
            <div className="images">
              <figure>
                <img src={preview} alt="Uploaded cell" />
                <figcaption>Your image</figcaption>
              </figure>
              {result && (
                <figure>
                  <img src={`data:image/png;base64,${result.gradcam_png_base64}`} alt="Grad-CAM" />
                  <figcaption>What influenced the model</figcaption>
                </figure>
              )}
            </div>

            {result && (
              <div className={tone(result.result)}>
                <h2>{result.result}</h2>
                <div className="meter">
                  <div style={{ width: `${result.defect_score * 100}%` }} />
                </div>
                <p>
                  Defect score {(result.defect_score * 100).toFixed(1)}% (above 50% counts as defective)
                </p>
                <a className="button" href={`/report/${result.id}`}>Download PDF report</a>
              </div>
            )}
          </section>
        )}

        <section className="card">
          <h3>Recent inspections</h3>
          {history.length === 0 && <p>No inspections yet. Upload an image to start.</p>}
          {history.map((h) => (
            <div className="row" key={h.id}>
              <div>
                <strong>{h.name}</strong>
                <small>{h.time}</small>
              </div>
              <span className={`badge ${tone(h.result)}`}>
                {h.result} {(h.score * 100).toFixed(1)}%
              </span>
              <a href={`/report/${h.id}`}>PDF</a>
            </div>
          ))}
        </section>
      </main>
    </>
  );
}
