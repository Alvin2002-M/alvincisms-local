from django.shortcuts import render,redirect,get_object_or_404
from students.models import Student,EducationLevel,LevelSubject
from results.models import Subject ,Assessment, AssessmentResults, Exam,Task,TaskResults,AssessResults
from django.db.models import Q
from django.contrib import messages
from .forms import ExamForm,SubjectForm,AssessForm,TaskForm
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from teachers.models import Teacher,TeacherAssignment,ClassTeacher,Stream,Class
from grading.calculations import(get_level,get_meaning,student_summary,subject_class_summary,class_mean,calculate_subject_score,majority_level)
from grading.models import AcademicSetting
from uuid import UUID
from accounts.decorators import role_required
from accounts.models import Staff
import uuid


@login_required
def teacher_enter_scores(request,exam_id):
    
    settings = AcademicSetting.objects.first() 
    staff = get_object_or_404(Staff,user=request.user)
    teacher = get_object_or_404(Teacher,staff_no = staff.staff_no) 
    

    assignments = TeacherAssignment.objects.filter(teacher=teacher).select_related('subject','student_class')

   
    assessmenttypes = AssessmentType.objects.all()
    search_query = request.GET.get('search','')
    selected_assignment_id = request.POST.get('assignment') or request.GET.get('assignment')
    
    selected_assignment = None
    if selected_assignment_id:
           try:
              selected_assignment = assignments.filter(id=selected_assignment_id).first()
           except (ValueError, TypeError):
              selected_assignment = None
   
    exam = get_object_or_404(Exam,id=exam_id)

    filters = Q()
    
    if selected_assignment:
        filters &= Q(student_class = selected_assignment.student_class) & Q(stream=selected_assignment.stream)
        
    if search_query:
            filters &= (Q(first_name__icontains = search_query)|
                        Q(last_name__icontains = search_query)|
                        Q(admission_num__iexact = search_query))
    students = Student.objects.filter(filters).distinct()

    if selected_assignment:
        results = AssessmentResults.objects.filter(exam=exam,student__in=students,subject=selected_assignment.subject).select_related('assessmenttype')
        
        
    else:
        results = AssessmentResults.objects.none()
    
    if not selected_assignment:
        students = Student.objects.none()


    
    result_lookup ={f"score_{r.student.id}_{r.assessmenttype.id}":r.score
                    for r in results}


    

    if request.method == "POST" and selected_assignment:
        for student in students:
                 for atype in assessmenttypes:
                    key = f"score_{student.id}_{atype.id}"
                    score= request.POST.get(key)

                    if score is not None and score.strip() != "":
                        try:
                             score = float(score)
                        except ValueError:
                            messages.error(request, "ivalid score entered")
                            return render(request, 'results/enter_score.html',locals())

                        if  not (0 <= score <= 100):
                            messages.error(request,'The score must be between 0 and 100')
                            return render(request, 'results/enter_score.html',locals())

                        
                        AssessmentResults.objects.update_or_create(
                            student = student,
                            subject = selected_assignment.subject,
                            assessmenttype = atype,
                            exam = exam,
                            defaults = {'score':float(score)}
                            )

        messages.success(request,"students results added succesfully")                       
        url = reverse('results:enter_result',args=[exam.id])
        return redirect(f"{url}?assignment={selected_assignment.id if selected_assignment else ''}&search={search_query or ''}")
        
                        

                        
        
    return render(request,"results/enter_score.html",{
        'students':students,
        'assessmenttypes':assessmenttypes,
        'results':results,
        'assignments':assignments,
        'selected_assignment':selected_assignment,
        'search_query':search_query,
        'exam':exam,
        'teacher':teacher,
        'result_lookup':result_lookup,
        'settings':settings

    })
    





def exam_storage(request):
    settings = AcademicSetting.objects.first() 
    exams = Exam.objects.all()
    search_query = request.POST.get('exam')
    filters = Q()

    if search_query:
        filters &= (Q(name__icontains = search_query)|
                    Q(term__icontains = search_query)|
                    Q(year__icontains = search_query))
    exams = Exam.objects.filter(filters)

    context = {'exams':exams,
               'settings':settings}
                                                        
    return render(request, 'results/exam_storage.html',context)

def class_exam_storage(request):
    settings = AcademicSetting.objects.first() 
    class_teacher = get_object_or_404(ClassTeacher,user=request.user)
    exams = Exam.objects.none()
    search_query = request.GET.get('exam')
    filters = Q()

    if search_query:
        filters &= (Q(name__icontains = search_query)|
                    Q(term__icontains = search_query)|
                    Q(year__icontains = search_query))
    exams = Exam.objects.filter(filters)

    context = {'exams':exams,
              'class_teacher':class_teacher,
              'settings':settings}
    return render(request, 'results/class_exam_storage.html',context)

@login_required
@role_required('teacher')
def teacher_exam_storage(request):
    teacher = get_object_or_404(Staff,user=request.user)
    exams = Exam.objects.all()
    search_query = request.GET.get('search','')
    filters = Q()

    if search_query:
        filters &= (Q(name__icontains = search_query)|
                    Q(term__icontains = search_query)|
                    Q(year__icontains = search_query))
    exams = Exam.objects.filter(filters)
    context = {'teacher':teacher,
               'exams':exams,
               'search_query':search_query}
    return render(request,"results/teacher_exam_storage.html",context)
@login_required
def subject_exam_storage(request):
    settings = AcademicSetting.objects.first() 
    staff = get_object_or_404(Staff,user=request.user)
    teacher = get_object_or_404(Teacher,staff_no = staff.staff_no)
    exams = Exam.objects.all()
    search_query = request.POST.get('search','')

    if search_query:
        exams = exams.filter(Q(name__icontains = search_query)|
                             Q(term__icontains = search_query)|
                             Q(year__icontains = search_query))
    context = {'exams':exams,
               'search_query':search_query,
               'teacher':teacher,
               'settings':settings}
    return render(request, 'results/subject_exam_storage.html',context)
 






def add_exam(request):
    settings = AcademicSetting.objects.first() 

    if request.method == "POST":
        form = ExamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Exam created successfully")
            return redirect('results:exams_list')
    else:
        form = ExamForm()
    
    context = {'form':form,
               'settings':settings}
            
    return render(request, 'results/add_exam.html',context)


def exams_list(request):
    settings = AcademicSetting.objects.first() 

    exams = Exam.objects.all()
    search_query = request.POST.get('search','')

    if search_query:
        exams =exams.filter(Q(name__icontains = search_query)|
                            Q(term__icontains = search_query)|
                            Q(year__iexact = search_query))
    context = {'exams':exams,
               'settings':settings}
        
    return render(request,'results/exams_list.html',context)

def generate_report(request ,student_id,exam_id):

    settings = AcademicSetting.objects.first()
    student = get_object_or_404(Student,id=student_id)
    exam = get_object_or_404(Exam,id=exam_id)
    ed_level = student.ed_level
    subjects = Subject.objects.filter(
          classsubject__grade=student.student_class
          )
    assessmenttypes = AssessmentType.objects.all()
    show_scores = request.GET.get("show_scores") == "1"

    results = AssessmentResults.objects.filter(student=student,exam=exam)


    report_data = []
    total_score =0
    overall_count = 0
    student_levels = []
    for subject in subjects:
        subject_results = results.filter(subject=subject)
        score = calculate_subject_score(subject,exam,student)
        level = get_level(score)
        meaning = get_meaning(score)
        student_levels.append(level)
        
        total_score += score if score else 0
        overall_count += 1 if score else 0
    

          

        report_data.append({
            'subject':subject.name,
            'scores':{r.assessmenttype.name:r.score for r in subject_results},
            'score': score,
            'level':level,
            'meaning':meaning,
            'remarks': []
        })
    
    overall_average = total_score / overall_count
    overall_level = majority_level(student_levels)

    if overall_level == 'Mixed':
        overall_level = get_level(overall_average)
    else:
         overall_level
    


    
    
    return render(request, 'results/report_card.html',{
        'student':student,
        'exam':exam,
        'assessmenttypes':assessmenttypes,
        'level':level,
        'overall_average':overall_average,
        'overall_level':overall_level,
        'report_data':report_data,
        'SHOW_NUMERIC_SCORES':show_scores,
        'meaning':meaning,
        'settings':settings})

@login_required
def student_results(request):
    settings = AcademicSetting.objects.first()

    student = request.user.student

    assessmenttypes =AssessmentType.objects.all
    student_results = AssessmentResults.objects.filter(student=student).select_related('exam','assessmenttype','subject')

    exams ={}
    for r in student_results:
        exam_id = r.exam.id
        if exam_id not in exams:
            exams[exam_id] = {
                'exam':r.exam,
                'subjects':{}
            }
        if r.subject.name not in exams[exam_id]['subjects']:
            exams[exam_id]['subjects'][r.subject.name] = []
        exams[exam_id]['subjects'][r.subject.name].append({
            'assessmenttype':r.assessmenttype,
            'score':r.score
        })
    context ={'student':student,
              'assessmenttypes':assessmenttypes,
              'exams':exams.values,
              'settings':settings}
    return render(request, 'results/student_results.html',context)

def delete_exam(request,exam_id):
    exam = get_object_or_404(Exam, id = exam_id)
    if request.method == 'POST':
        exam.delete()
        return redirect('results:exams_list')
    return render(request,'results/confirm_exam_delete.html')


def view_results(request,exam_id):
    settings = AcademicSetting.objects.first()
    assessmenttypes = AssessmentType.objects.all()
    exam = get_object_or_404(Exam,id = exam_id)
    selected_stream = request.GET.get('stream')
    search_query = request.GET.get('search','')
    selected_subject_id = request.POST.get('subject') or request.GET.get('subject')
    selected_class_id = request.GET.get('class') or request.POST.get("class")
    subjects = Subject.objects.all() 

    selected_class = None 
    if selected_class_id:
        try:
            selected_class = Class.objects.get(id =selected_class_id)
        except (ValueError,TypeError):
            selected_class = None
        level = selected_class.education_level
        subjects = subjects.filter(levelsubject__level = level)

    
    selected_subject = None
    if selected_subject_id :
        try:
            selected_subject = subjects.get(id = selected_subject_id)
        except (ValueError,TypeError):
            selected_subject = None

    if selected_subject and selected_class:
        subjects = subjects.filter(levelsubject__level = selected_class.education_level)
        if selected_subject and selected_subject not in subjects:
            messages.error(request,"the selected subject does not belong to the selected class")
            return render(request, 'results/view_results.html',locals()) 




        
    


    filters = Q()

    if selected_class:
        filters &= Q(student_class = selected_class)

    if selected_stream:
        filters &= Q(stream=selected_stream)


    if search_query:
        filters &=(Q(first_name__icontains = search_query)|
                   Q(last_name__icontains = search_query)|
                   Q(admission_num__iexact = search_query))
        
    students = Student.objects.filter(filters).distinct()
    classes = Class.objects.all()
    streams = students.values_list('stream', flat =True).distinct()


    if selected_subject:
         results = AssessmentResults.objects.filter(student__in = students,
                                             exam = exam,
                                             subject = selected_subject).select_related('assessmenttype')
    else:
        results = AssessmentResults.objects.none()

    if not selected_subject:
        students = Student.objects.none()

    


   
    

    if request.method == 'POST' and selected_subject:
        for student in students:               
                for atype in assessmenttypes:
                    key = f"score_{student.id}_{atype.id}"
                    score = request.POST.get(key)

                    if score is not None  and score.strip() != '':
                        try:
                            score = float(score)
                        except ValueError:
                            messages.error(request, 'invalid score entered')
                            return render(request, 'results/view_results.html',locals())
                        
                        if not (0<=score<=100):
                            messages.error(request, 'please enter a valid score')
                            return render(request, 'results/view_results.html',locals())
                        
                        AssessmentResults.objects.update_or_create(
                            student = student,
                            subject = selected_subject,
                            assessmenttype = atype,
                            exam = exam,
                            defaults={'score':float(score)}
                            
                        )

        messages.success(request, 'student results saved successfully')
        url = reverse('results:view_results',args=[exam.id])
        return redirect(f"{url}?subject={selected_subject.id if selected_subject else ""}&class={selected_class.id if selected_class else ''}&stream={selected_stream or ''}&search={search_query or ''}")

    result_lookup = {}
    for r in results:
        key = f"score_{r.student.id}_{r.assessmenttype.id}"
        result_lookup[key] = r.score


    student_results = []
    if selected_subject:
      for student in students:
        
          student_result = {'student':student,
                           'subject':{}}
         
          score = calculate_subject_score(selected_subject,exam,student)
          level = get_level(score)
          student_result['subject'][selected_subject.id]={'score':score,
                                     'level':level}
          student_results.append(student_result)
        
    
    
    
    
    context = {
        'students':students,
        'subjects':subjects,
        'assessmenttypes':assessmenttypes,
        'exam':exam,
        'selected_class':selected_class,
        'selected_stream':selected_stream,
        'search_query':search_query,
        'classes':classes,
        'streams':streams,
        'results':results,
        'selected_subject':selected_subject,
        'student_results':student_results,
        'result_lookup':result_lookup,
        'settings':settings
    }
    
    
    
    return render(request, 'results/view_results.html',context) 


@login_required
def class_results(request,exam_id):
    
    settings = AcademicSetting.objects.first()
    class_teacher = get_object_or_404(ClassTeacher,user=request.user)
    students = Student.objects.filter(student_class=class_teacher.class_assigned,stream=class_teacher.stream)
    exam = get_object_or_404(Exam,id=exam_id)
    
    results = AssessmentResults.objects.filter(student__in = students,exam=exam).select_related('student','subject','assessmenttype')
    show_scores = request.GET.get("show_scores") == "1"
    subjects = Subject.objects.all()
    assessmenttypes = AssessmentType.objects.all()
    student_no = students.count()
    results_data = []
  
    student_count = 0
    overall_average_total = 0
    students_levels = []
    for student in students:
        student_data = {'student':student,
                        'subjects':{},
                        }
        
        ed_level = student.ed_level
        subjects = Subject.objects.filter(
        levelsubject__level=ed_level
        )
        
        
    
        subjects_levels = []
        scores = []
        for subject in subjects:
            score = calculate_subject_score(subject,exam,student)
            level = get_level(score)
            subjects_levels.append(level)
            scores.append(score) if score != -1 else 0
            
            student_data['subjects'][subject.id]={'score':score,
                                                    'level':level}
                                                    
            
        overall_average = sum(scores) / len(scores) if scores else 0
        overall_level = majority_level(subjects_levels)

        if overall_level == 'Mixed':
            overall_level = get_level(overall_average)
        else:
            overall_level

        student_count += 1 if overall_average else 0
        students_levels.append(overall_level)
        overall_average_total += overall_average

            #overall average
        student_data['overall_average'] = overall_average
        student_data['overall_level'] = overall_level

        results_data.append(student_data)

        
    #students_levels = [student['overall_level'] for student in results_data] 
    #students_results = [student['overall_average'] for student in results_data] 
    class_level = majority_level(students_levels)
    class_average = overall_average_total / student_count if student_count else 0


    subject_summaries =[]
    for subject in subjects:
        subject_result =subject_class_summary(students,subject,exam)
        subject_summaries.append(subject_result) 

    
    context = {'students':students,
               'subjects':subjects,
               'results_data':results_data,
               'class_teacher':class_teacher,
               'SHOW_NUMERIC_SCORES':show_scores,
               'class_average':class_average,
               'class_level':class_level,
               'student_no':student_no,
               'student_count':student_count,
               'subject_summaries':subject_summaries,
               'exam':exam,
               'assessmenttypes':assessmenttypes,
               'settings':settings
               }
    
    return render(request, 'results/class_results.html',context)
@login_required
def subject_performance(request,exam_id):
    
    settings = AcademicSetting.objects.first()
    staff = get_object_or_404(Staff,user = request.user)
    teacher = get_object_or_404(Teacher,staff_no = staff.staff_no)
    assignments = TeacherAssignment.objects.filter(teacher=teacher).select_related('teacher','student_class','subject')
    subjects = assignments.values_list('subject',flat=True).distinct()
    search_query = request.POST.get('search','')
    exam = get_object_or_404(Exam, id=(exam_id))
    show_scores = request.GET.get("show_scores") == "1"

    selected_assignment_id = request.POST.get('assignment') or request.GET.get('assignment')
    selected_assignment = None
    if selected_assignment_id:
        try:
            selected_assignment = assignments.filter(id=UUID(selected_assignment_id)).first()
        except (ValueError,TypeError):
            selected_assignment = None
    
    filters = Q()

    if selected_assignment:
        filters &= Q(student_class=selected_assignment.student_class) & Q( stream=selected_assignment.stream)

    if search_query:
        filters &= (Q(first_name__icontains = search_query)|
                    Q(last_name__icontains = search_query)|
                    Q(admission_num__iexact = search_query))
        
    students = Student.objects.filter(filters)
    results = AssessmentResults.objects.filter(exam=exam,student__in=students).select_related('student','exam','subject','assessmenttype')
    
    if selected_assignment:
        results = results.filter(exam=exam,student__in=students,subject=selected_assignment.subject)
    else:
        results = results.none()

    if not selected_assignment:
        students = students.none()
    
    subject_result = []
    if selected_assignment:  
           subject = selected_assignment.subject
           subject_result = subject_class_summary(students,subject,exam)
        

    
    

    context = {'subject_result':subject_result,
               'selected_assignment':selected_assignment,
               'assignments':assignments,
               'search_query':search_query,
               'SHOW_NUMERIC_SCORES':show_scores,
               'settings':settings}

    return render(request, 'results/subject_performance.html',context)

def add_subject(request):
    settings = AcademicSetting.objects.first()
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid:
            form.save()
            return redirect('results:subjects_list')
    else:
        form = SubjectForm()
    context = {'form':form,
               'settings':settings}
    return render(request,'results/add_subject.html',context)

def edit_subject(request,subject_id):
    settings = AcademicSetting.objects.first()
    subject = get_object_or_404(Subject,id=subject_id)
    if request.method == 'POST':
        form = SubjectForm(request.POST,instance=subject)
        if form.is_valid:
            form.save()
            return redirect('results:subjects_list')
    else:
        form = SubjectForm(instance=subject)

    context = {'form':form,
               'subject':subject,
               'settings':settings}

    return render(request,'results/edit_subject.html',context)
def delete_subject(request,subject_id):
    
    settings = AcademicSetting.objects.first()
    subject = get_object_or_404(Subject,id=subject_id)
    if request.method == 'POST':
        subject.delete()
        return redirect('results:subjects_list')
    
    context = {'subject':subject,
               'settings':settings}
    
    return render(request,'results/delete_subject.html',context)
                                                      




def subjects_list(request):
    settings = AcademicSetting.objects.first()
    subjects = Subject.objects.all()

    context = {'subjects':subjects,
               'settings':settings}
    return render(request,'results/subjects_list.html',context)

def exams_by_class(request,class_id):
    
    settings = AcademicSetting.objects.first()
    results = AssessmentResults.objects.all()
    exam_class = get_object_or_404(Class,id=class_id)

    exams = Exam.objects.all()

    search_query = request.POST.get('search','')
    
    if search_query:
        exams = exams.filter(Q(name__icontains = search_query)|
                             Q(term__icontains = search_query)|
                             Q(year__icontains = search_query))
        
    context = {'exams':exams,
               'search_query':search_query,
               'exam_class':exam_class,
               'settings':settings}
        
    return render(request, 'results/exams_by_class.html',context)
        
def results_by_class(request,class_id,exam_id):
    settings = AcademicSetting.objects.first()
    
   # ed_level = get_object_or_404(EducationLevel,id=edlevel_id)
    result_class= get_object_or_404(Class,id=class_id)
    exam = get_object_or_404(Exam,id=exam_id)
    students = Student.objects.filter(student_class=result_class)
    search_query = request.GET.get('search','')
    selected_stream = request.GET.get('stream')
    streams = students.values_list('stream',flat=True).distinct()
    show_scores = request.GET.get("show_scores") == "1"
    subjects = Subject.objects.filter(levelsubject__level = result_class.education_level)
    

    filters = Q()

    if selected_stream:
        filters &= Q(stream = selected_stream)
    if search_query:
        filters &= (Q(first_name__icontains = search_query)|
                    Q(last_name__icontains = search_query)|
                    Q(admission_num__iexact = search_query))
    
    students = students.filter(filters).distinct()


    if selected_stream:
        students = students.filter(stream=selected_stream)
        results_data =[]
        total_overall_average =0
        student_count =0
        student_levels =[]
        student_no = students.count()

        for student in students:
          student_result = {'student':student,
                          'subjects':{}}
          
          
          
          
          scores=[]
          subject_levels =[]
          for subject in subjects:
             score=calculate_subject_score(subject,exam,student)
             level = get_level(score)
             scores.append(score) if score != -1 else 0
             subject_levels.append(level)
             student_result['subjects'][subject.id] = {'score':score,
                                                      'level':level}
        
          overall_average = sum(scores) / len(scores) if scores else 0
          overall_level = majority_level(subject_levels)

          if overall_level == 'Mixed':
             overall_level = get_level(overall_average)
          else:
             overall_level
        
          student_count += 1 if overall_average else 0
          total_overall_average += overall_average
          student_levels.append(overall_level)

          student_result['overall_average'] = overall_average
          student_result['overall_level'] = overall_level

          results_data.append(student_result)
    
        class_average = total_overall_average / student_count if student_count else 0
        class_level = majority_level(student_levels)

        subject_summaries =[] 
        for subject in subjects:
           subject_result =subject_class_summary(students,subject,exam)
           subject_summaries.append(subject_result) 

    
    results_data =[]
    total_overall_average =0
    student_count =0
    student_levels =[]
    student_no = students.count()
    for student in students:
        student_result = {'student':student,
                          'subjects':{}}
               
        
        scores=[]
        subject_levels =[]
        for subject in subjects:
            score=calculate_subject_score(subject,exam,student)
            level = get_level(score)
            scores.append(score) if score != -1 else 0
            subject_levels.append(level)
            student_result['subjects'][subject.id] = {'score':score,
                                                      'level':level}
        
        overall_average = sum(scores) / len(scores) if scores else 0
        overall_level = majority_level(subject_levels)

        if overall_level == 'Mixed':
            overall_level = get_level(overall_average)
        else:
            overall_level
        
        student_count += 1 if overall_average else 0
        total_overall_average += overall_average
        student_levels.append(overall_level)

        student_result['overall_average'] = overall_average
        student_result['overall_level'] = overall_level

        results_data.append(student_result)
    
    class_average = total_overall_average / student_count if student_count else 0
    class_level = majority_level(student_levels)

    subject_summaries =[] 
    for subject in subjects:
        subject_result =subject_class_summary(students,subject,exam)
        subject_summaries.append(subject_result) 

    context = {'results_data':results_data,
               'students':students,
               'streams':streams,
               'selected_stream':selected_stream,
               'class_average':class_average,
               'class_level':class_level,
               'result_class':result_class,
               'subject_summaries':subject_summaries,
               'subjects':subjects,
               'SHOW_NUMERIC_SCORES':show_scores,
               'exam':exam,
               'student_no':student_no,
               'student_count':student_count,
               'settings':settings
    }
    
    return render(request,'results/results_by_class.html',context)
    
def school_results(request):
    settings = AcademicSetting.objects.first()

    context = {"settings":settings}
    return render(request, 'results/school_results.html',context)

def class_list_exams(request,edlevel_id):
    
    settings = AcademicSetting.objects.first()
    ed_level = get_object_or_404(EducationLevel,id=edlevel_id)
    classes = Class.objects.filter(education_level = ed_level)

    context = {'classes':classes,
               'settings':settings}
    return render(request,'results/class_list_exams.html',context)

def edlist_exams(request):
    settings = AcademicSetting.objects.first()
    ed_levels = EducationLevel.objects.all()

    context = {'ed_levels':ed_levels,
               'settings':settings}
    return render(request,'results/ed_list_exams.html',context)


def assessment_list(request):
    assessments = Assessment.objects.all()
    context = {"assessments":assessments}
    return render(request,"results/assessment_list.html",context)
    

def create_assessment(request):
    staff = get_object_or_404(Staff,user=request.user)
    teacher = get_object_or_404(Teacher,staff_no = staff.staff_no)
    assignments = TeacherAssignment.objects.filter(teacher=teacher)

    selected_assignment_id = request.POST.get("assignment") or request.GET.get("assignment")

    selected_assignment = None
    if selected_assignment_id:
        selected_assignment = assignments.get(id=uuid.UUID(selected_assignment_id))

    if request.method == "POST" and selected_assignment:
        form = AssessForm(request.POST)
        if form.is_valid():
            assessment = form.save(commit=False)

            assessment.subject = selected_assignment.subject
            assessment.stream = selected_assignment.stream
            assessment.save()

            scoring_method = form.cleaned_data.get("scoring_method")
            if scoring_method == "tasks":
                task_names = request.POST.getlist("tasks")
                for i,task_name in enumerate(task_names,start=1):
                    max = request.post.get(f"scoretask_{i}_assess")

                    Task.objects.create(name = task_name,
                                        max_score = max,
                                        assessment=assessment)

            return redirect("results:assessment_list")

    else:
        form = AssessForm()
    context ={"assignments":assignments,
              "teacher":teacher,
              "form":form,
              "seleceted_assignment":selected_assignment}
    return render(request,"results/create_assessment.html",context)

def edit_assessment(request,assessment_id):
    assessment = get_object_or_404(Assessment,id=assessment_id)

    if request.method == "POST":
        form = AssessForm(request.POST,instance=assessment)

        if form.is_valid():
            form.save()
    else:
        form = AssessForm(instance=assessment)

    context = {"assessment":assessment,
               "form":form}

    return render(request,"results/edit_assessment.html",context)


def delete_assessment(request,assessment_id):
    assessment = get_object_or_404(Assessment,id=assessment_id)

    if request.method == "POST":
        assessment.is_delete = True

    context = {"assessment":assessment}

    return render(request,"results/confirm_delete_assessment",context)

def edit_task(request,task_id):
    task = get_object_or_404(task,id=task_id)

    if request.method == "POST":
        form = TaskForm(request.POST,instance=task)

        if form.is_valid():
            form.save()
    else:
        form = TaskForm(instance=task)

    context = {"task":task,
               "form":form}

    return render(request,"results/edit_assessment.html",context)


def delete_task(request,task_id):
    task = get_object_or_404(Assessment,id=task_id)

    if request.method == "POST":
        task.is_delete = True

    context = {"task":task}
    
    return render(request,"results/confirm_delete_assessment",context)

def teacher_assessment_results(request,assessment_id):
    assessment = get_object_or_404(Assessment,id=assessment_id)
    tasks = Task.objects.filter(assessment=assessment)
    students = Student.objects.filter(stream = assessment.stream)

    task_results = TaskResults.objects.filter(student__in = students,task__in = tasks)
    assess_results = AssessResults.objects.filter(assessment=assessment,student__in = students)
    result_lookup ={}


    if request.method == "POST":
       tasks_exists = tasks.exists()

       if tasks_exists:
         task_scores = []
         for student in students:
            for task in tasks:
              key = f"score_{student.id}_{task.id}"
              score = request.POST.get(key)

              task_scores.append(score)

              if score == "":
                 messages.error(request,"Please enter a score!")

              try:
                 score = float(score)
              except ValueError as e:
                 messages.error(request,f"Please correct: {e.detail}")

              if score < 0:
                 messages.error(request,"Please the score cannot be negative")

              if score > task.max_score:
                 messages.error(request,f"The score for the above task cannot exceed {task.max_score}.")

              TaskResults.objects.update_or_create(
                 student = student,
                 task = task,
                 defaults={"score":float(score)}
             )
            total_score = sum(task_scores)
            AssessResults.objects.update_or_create(
                student = student,
                assessment = assessment,
                default = {"score":float(total_score)}
                
            )
       else:
           for student in students:
               key = f"score_{student.id}" 
               score = request.POST.get(key)

               if score == "":
                    messages.error(request,"Please enter a score!")

               try:
                  score = float(score)
               except ValueError as e:
                   messages.error(request,f"Please correct: {e.detail}")

               if score < 0:
                   messages.error(request,"Please the score cannot be negative")
                
               if score > assessment.max_score:
                   messages.error(request,f"The score for the above assessment cannot exceed {task.max_score}.")

               AssessResults.objects.update_or_create(
                   student = student,
                   assessment = assessment,
                   defaults={"score":float(score)}

               )  
                             
               
    context = {
        "students":students,
        "tasks":tasks,
        "assessment":assessment,
        "results":task_results,
        "assess_results":assess_results,
        "tasks_exists":tasks_exists,
        "lookup":result_lookup
    }

    return render(request,"results/teacher_assessment_results.html",context)

    

    

            

                
















    
# Create you