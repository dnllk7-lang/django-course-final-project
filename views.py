from django.shortcuts import get_object_or_404, render
from .models import Course, Enrollment, Question, Choice, Submission


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    enrollment = Enrollment.objects.get(user=user, course=course)

    selected_ids = []
    for key in request.POST:
        if key.startswith('choice'):
            selected_ids.append(int(request.POST[key]))

    submission = Submission.objects.create(enrollment=enrollment)
    submission.choices.set(selected_ids)
    submission.save()

    return render(
        request,
        'onlinecourse/exam_result_bootstrap.html',
        {
            'course': course,
            'selected_ids': selected_ids,
            'grade': 0,
        },
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list('id', flat=True))

    total_grade = 0
    possible_grade = 0

    for question in course.question_set.all():
        possible_grade += question.grade
        if question.is_get_score(selected_ids):
            total_grade += question.grade

    score = int((total_grade / possible_grade) * 100) if possible_grade > 0 else 0

    context = {
        'course': course,
        'grade': score,
        'choices': selected_ids,
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
