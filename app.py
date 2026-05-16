import os
import json
from flask import Flask, render_template, request, session
from lib.data import catalog, compute_recommendations, record_feedback, get_explanation

app = Flask(__name__)
app.secret_key = os.urandom(24)

@app.route('/', methods=['GET', 'POST'])
def index():
    recommendations = []
    selected_tags = []
    error = None

    if request.method == 'POST':
        selected_tags = request.form.getlist('tags')
        if not selected_tags:
            error = 'Please select at least one interest or course area.'
        else:
            try:
                recommendations = compute_recommendations(selected_tags)
            except Exception as e:
                error = f'Could not compute recommendations: {e}'

    return render_template(
        'index.html',
        recommendations=recommendations,
        selected_tags=selected_tags,
        all_tags=sorted(set(tag for course in catalog for tag in course['tags'])),
        error=error
    )

@app.route('/feedback', methods=['POST'])
def feedback():
    course_id = request.form.get('course_id')
    vote = request.form.get('vote')
    selected_tags = request.form.getlist('selected_tags')
    if course_id and vote in ('up', 'down'):
        record_feedback(course_id, vote)
    # re-render with updated weights
    recommendations = compute_recommendations(selected_tags) if selected_tags else []
    return render_template(
        'index.html',
        recommendations=recommendations,
        selected_tags=selected_tags,
        all_tags=sorted(set(tag for course in catalog for tag in course['tags'])),
        error=None
    )

if __name__ == '__main__':
    app.run(debug=True)
# not sure why
# hmm
