#!/usr/bin/env python3
"""
REST API Server for Radio Transcriptions

Provides endpoints for the Matrix Portal M4 and other clients to access transcriptions.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from typing import Optional


app = Flask(__name__)
CORS(app)

# Global database reference (set by main transcriber)
database = None


@app.route('/')
def index():
    """API information endpoint"""
    return jsonify({
        "name": "Radio Transcription API",
        "version": "1.0.0",
        "endpoints": {
            "/health": "Health check",
            "/transcriptions": "Get recent transcriptions",
            "/transcriptions/latest": "Get the latest transcription",
            "/transcriptions/talkgroup/<talkgroup>": "Get transcriptions for a specific talkgroup",
            "/stats": "Get statistics"
        }
    })


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "transcriptions_count": len(database.get_all()) if database else 0
    })


@app.route('/transcriptions')
def get_transcriptions():
    """
    Get recent transcriptions

    Query parameters:
        limit: Number of transcriptions to return (default: 10, max: 100)
    """
    if not database:
        return jsonify({"error": "Database not initialized"}), 500

    limit = request.args.get('limit', default=10, type=int)
    limit = min(limit, 100)  # Cap at 100

    transcriptions = database.get_recent(limit=limit)

    return jsonify({
        "count": len(transcriptions),
        "transcriptions": [t.to_dict() for t in transcriptions]
    })


@app.route('/transcriptions/latest')
def get_latest():
    """Get the most recent transcription"""
    if not database:
        return jsonify({"error": "Database not initialized"}), 500

    transcriptions = database.get_recent(limit=1)

    if not transcriptions:
        return jsonify({"error": "No transcriptions available"}), 404

    return jsonify(transcriptions[0].to_dict())


@app.route('/transcriptions/talkgroup/<talkgroup>')
def get_by_talkgroup(talkgroup: str):
    """
    Get transcriptions for a specific talkgroup

    Query parameters:
        limit: Number of transcriptions to return (default: 10, max: 100)
    """
    if not database:
        return jsonify({"error": "Database not initialized"}), 500

    limit = request.args.get('limit', default=10, type=int)
    limit = min(limit, 100)

    transcriptions = database.get_by_talkgroup(talkgroup, limit=limit)

    return jsonify({
        "talkgroup": talkgroup,
        "count": len(transcriptions),
        "transcriptions": [t.to_dict() for t in transcriptions]
    })


@app.route('/stats')
def get_stats():
    """Get statistics about transcriptions"""
    if not database:
        return jsonify({"error": "Database not initialized"}), 500

    all_transcriptions = database.get_all()

    # Calculate statistics
    total_count = len(all_transcriptions)
    talkgroups = set(t.talkgroup for t in all_transcriptions)
    avg_confidence = sum(t.confidence for t in all_transcriptions) / total_count if total_count > 0 else 0

    # Get most active talkgroup
    talkgroup_counts = {}
    for t in all_transcriptions:
        talkgroup_counts[t.talkgroup] = talkgroup_counts.get(t.talkgroup, 0) + 1

    most_active_talkgroup = max(talkgroup_counts.items(), key=lambda x: x[1])[0] if talkgroup_counts else None

    return jsonify({
        "total_transcriptions": total_count,
        "unique_talkgroups": len(talkgroups),
        "average_confidence": round(avg_confidence, 2),
        "most_active_talkgroup": most_active_talkgroup,
        "talkgroup_counts": talkgroup_counts
    })


def start_api_server(db, port: int = 5000):
    """
    Start the Flask API server

    Args:
        db: TranscriptionDatabase instance
        port: Port to run the server on
    """
    global database
    database = db

    print(f"[API] Starting server on http://0.0.0.0:{port}")
    print(f"[API] Endpoints:")
    print(f"[API]   - http://localhost:{port}/")
    print(f"[API]   - http://localhost:{port}/transcriptions/latest")
    print(f"[API]   - http://localhost:{port}/transcriptions")
    print(f"[API]   - http://localhost:{port}/stats")

    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    print("Run this through transcriber.py, not directly")
