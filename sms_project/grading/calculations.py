from results.models import AssessmentResults
from .models import AcademicSetting,GradeBoundary,LevelBoundary
from collections import Counter




def calculate_subject_score(subject,exam,student):
    #school = get_object_or_404(School,id=school_id)
    settings = AcademicSetting.objects.first()

    rows = AssessmentResults.objects.filter(subject=subject,
                                            exam=exam,
                                            student=student).select_related('assessmenttype')
    
    method = settings.calculation_method if settings else "sum"

    scores = [r.score for r in rows]  

    if not scores:
        return -1  
    elif method == "sum":
        return sum(scores)

    elif method == "average":
        return sum(scores) / len(scores)

    elif method == "weighted":
        total = 0
        weight_sum =0

        for r in rows:
            total += r.score * r.assessmenttype.weight 
            weight_sum += r.assessmenttype.weight
        return total / weight_sum if weight_sum else 0

    return -1



def get_grade(score):
    grades = GradeBoundary.objects.filter(
        
    ).order_by('-min_score')

    for g in grades:
        if score >= g.min_score:
            return g.grade

    return "-"
def get_points(score):
    grades = GradeBoundary.objects.filter().order_by('-min_score')

    for g in grades:
        if score >= g.min_score:
            return g.points
    return "-"





def get_level(score):
    settings = AcademicSetting.objects.first()

    if settings.curriculum_type == 'cbc':
        levels = LevelBoundary.objects.all()

        for l in levels:
            if score >= l.min_score and score <= l.max_score:
                return l.level
            
        
        return '-'
                
def student_summary(student,exam,subjects):

    scores =[]
    student_levels=[]
    subject_results = []
    for subject in subjects:
        score = calculate_subject_score(subject,exam,student)
        level = get_level(score)
        scores.append(score) if score != -1 else 0
        student_levels.append(level)
        subject_results.append({
            "subject":subject,
            "score":score,
            "level":level
        })
    
    avg = sum(scores) / len(scores) if scores else 0

    if "N/A" in student_levels:
        student_level = "N/A"
    else:
        student_level = majority_level(student_levels)

    if student_level == "Mixed":
        get_level(avg)
    else:
        student_level

    return{"subject_results":subject_results,
           'student_overall_average':avg,
           'student_overall_level':student_level}

def subject_class_summary(students,subject,exam):
    scores = []
    subject_levels=[]

    for student in students:
        score = calculate_subject_score(subject,exam,student)
        level = get_level(score)
        scores.append(score) if score != -1 else 0
        subject_levels.append(level)
    mean = sum(scores) / len(scores) if scores else 0
    subject_level = majority_level(subject_levels)

    if subject_level == 'Mixed':
        subject_level = get_level(mean)
    else:
        subject_level

    return{'subject':subject,
           'subject_mean':mean,
           'subject_level':subject_level}

def class_mean(student_summaries):

    avgs = [s['student_overall_average'] for s in student_summaries]

    return sum(avgs) / len(avgs) if avgs else 0

def majority_level(levels):
    settings = AcademicSetting.objects.first()

    if settings.curriculum_type == 'cbc':
        clean = [x for x in levels if x and x != 'N/A']

        if not clean:
            return "N/A"
        
        counts = Counter(clean)
        highest = max(counts.values())
        winners = [k for k,v in counts.items() if v == highest]

        if len(winners) == 1:
            return winners[0]
        return 'Mixed'

def get_meaning(score):
    
    settings = AcademicSetting.objects.first()

    if settings.curriculum_type == 'cbc':
        levels =LevelBoundary.objects.all()

        for l in levels:
          if score >= l.min_score and score <= l.max_score:
            return l.meaning
          
        return '-'



    