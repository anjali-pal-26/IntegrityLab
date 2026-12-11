import csv
import io
import os

from flask import Flask, Response, flash, redirect, render_template, request, url_for

from config import DEFAULT_MONITOR_PATH
from fim.baseline import create_baseline, load_baseline
from fim.database import (get_alerts, get_scan, get_scans, init_db,
                          save_scan, severity_counts)
from fim.scanner import run_scan

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
init_db()


@app.route("/")
def dashboard():
    return render_template("index.html",
                           baseline=load_baseline(),
                           counts=severity_counts(),
                           scans=get_scans(10),
                           alerts=get_alerts(limit=10),
                           default_path=DEFAULT_MONITOR_PATH)


@app.route("/baseline", methods=["POST"])
def baseline():
    path = request.form.get("path", "").strip().strip('"')
    if not path or not os.path.isdir(path):
        flash(f"Folder not found: {path}", "error")
        return redirect(url_for("dashboard"))
    base = create_baseline(path)
    flash(f"Baseline created: {len(base['files'])} files hashed.", "success")
    return redirect(url_for("dashboard"))


@app.route("/scan", methods=["POST"])
def scan():
    try:
        result = run_scan()
    except FileNotFoundError as e:
        flash(str(e), "error")
        return redirect(url_for("dashboard"))
    scan_id = save_scan(result, source="web")
    return redirect(url_for("scan_detail", scan_id=scan_id))


@app.route("/scan/<int:scan_id>")
def scan_detail(scan_id):
    scan_row, alerts = get_scan(scan_id)
    if scan_row is None:
        flash("Scan not found.", "error")
        return redirect(url_for("dashboard"))
    return render_template("scan.html", scan=scan_row, alerts=alerts)


@app.route("/alerts")
def alerts():
    severity = request.args.get("severity") or None
    return render_template("alerts.html", alerts=get_alerts(severity), severity=severity)


@app.route("/export/alerts.csv")
def export_alerts():
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "scan_id", "detected_at", "severity", "change",
                     "path", "old_hash", "new_hash"])
    for a in get_alerts(limit=100000):
        writer.writerow([a["id"], a["scan_id"], a["detected_at"], a["severity"],
                         a["change"], a["path"], a["old_hash"], a["new_hash"]])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=fim_alerts.csv"})


if __name__ == "__main__":
    app.run(debug=True)
