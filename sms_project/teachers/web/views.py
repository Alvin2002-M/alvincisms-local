from django.shortcuts import render,redirect,get_object_or_404
from teachers.models import TeacherAssignment,Teacher,ClassTeacher,Class,Stream
from teachers.forms import TeacherForm,AddTeacherForm,EditTeacherForm,AddTeacherAssignmentForm,AddClassTeacherForm,EditClassTeacherForm,AddClassForm,AddStreamForm
from collections import defaultdict
from django.db.models import Q
from results.models import Subject
from grading.models import AcademicSetting


def teachers_assignments(request):
    assignments = TeacherAssignment.objects.select_related('teacher',
                                                           'student_class',
                                                           'subject')
    #teacher = get_object_or_404(Teacher,id =teacher_id)
    grouped_assign = defaultdict(list)
    
    for a in assignments:
        grouped_assign[a.teacher].append(a)

    result = []

    for teacher,assigns in grouped_assign.items():
        result.append({'teacher':teacher,
                       'assignments':assigns})
        
    context = {'data':result,
               'assignments':assignments,
               }

    return render(request, "assignments.html", context)
def add_teacher_assignment(request):
    if request.method == 'POST':
        form = AddTeacherAssignmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("teachers:teachers_assignments")
        print(form.errors)
    else:
        form=AddTeacherAssignmentForm()
        
        
    return render(request, 'add_teacher_assignment.html',{'form':form})

def edit_teacher_assignment(request,assignment_id):
    assignment=get_object_or_404(TeacherAssignment,id=assignment_id)
    if request.method == 'POST':
        form = TeacherForm(request.POST,instance=assignment)
        if form.is_valid():
            form.save()
            return redirect("teachers:teachers_assignments")
    else:
        form=TeacherForm(instance=assignment)
       
        
    return render(request, 'edit_teacher_assignment.html',{'form':form,
                                                           'assignment':assignment})

def delete_teacher_assignment(request,assignment_id):
    assignment=get_object_or_404(TeacherAssignment,id=assignment_id)
    if request.method == 'POST':
            assignment.delete()
            return redirect("teachers_assignments")
        
    return render(request, 'delete_teacher_assignment.html')

def teachers_list(request):
    teachers =Teacher.objects.all()     
    search_query = request.GET.get('search','')

    if search_query:
        teachers = teachers.filter(Q(first_name__icontains = search_query)|
                                   Q(last_name__icontains = search_query)|
                                   Q(teacher_num__iexact = search_query))
        

    return render(request, 'teachers_list.html',{'teachers':teachers,
                                                 'search_query':search_query})

def add_teacher(request):
    if request.method == 'POST':
        form = AddTeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teachers:teachers_list')
    else:
        form = AddTeacherForm()
        
    return render(request, 'add_teacher.html',{'form':form}) 

def edit_teacher(request,teacher_id):
    teacher = get_object_or_404(Teacher,id=teacher_id)
    if request.method == 'POST':
        form = EditTeacherForm(request.POST,instance=teacher)
        if form.is_valid():
            form.save()
            return redirect('teachers:teachers_list')
    else:
        form = EditTeacherForm(instance=teacher)
        
    return render(request, 'edit_teacher.html',{'form':form,
                                                'teacher':teacher})

def delete_teacher(request,teacher_id):
    teacher = get_object_or_404(Teacher,id=teacher_id)
    setting = AcademicSetting.objects.first()
    if request.method == 'POST':
        teacher.delete()
        return redirect('teachers_list')
    context = {"setting":setting,
               "teacher":teacher}
    return render(request, 'teacher_confirm_delete.html',context)


def class_teachers_list(request):
    class_teachers = ClassTeacher.objects.all()
    search_query = request.GET.get('search','')

    if search_query:
        class_teachers = class_teachers.filter(Q(first_name__icontains = search_query)|
                                               Q(last_name__icontains = search_query)|
                                               Q(class_teacher_num__iexact = search_query))
    context = {'search_query':search_query,
               'class_teachers':class_teachers}
    return render(request, 'class_teachers_list.html',context)

def add_class_teacher(request):
    if request.method == 'POST':
        form = AddClassTeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teachers:class_teachers_list')
    else:
        form = AddClassTeacherForm()
        
    return render(request, 'add_class_teacher.html',{'form':form}) 

def edit_class_teacher(request,class_teacher_id):
    class_teacher = get_object_or_404(ClassTeacher,id=class_teacher_id)
    if request.method == 'POST':
        form = EditClassTeacherForm(request.POST,instance=class_teacher)
        if form.is_valid():
            form.save()
            return redirect('teachers:class_teachers_list')
    else:
        form = EditClassTeacherForm(instance=class_teacher)
        
    return render(request, 'edit_class_teacher.html',{'form':form,
                                                'class_teacher':class_teacher})

def delete_class_teacher(request,class_teacher_id):
    class_teacher = get_object_or_404(ClassTeacher,id=class_teacher_id)
    if request.method == 'POST':
        class_teacher.delete()
        return redirect('teachers:class_teachers_list')
    return render(request, 'class_teacher_confirm_delete.html',{'class_teacher':class_teacher})

def add_class(request):
    if request.method == 'POST':
        form = AddClassForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teachers:class_list')
    else:
        form = AddClassForm()
    return render(request,'add_class.html',{'form':form})

def edit_class(request,class_id):
    student_class = get_object_or_404(Class,id=class_id)
    if request.method == 'POST':
        form = AddClassForm(request.POST,instance=student_class)
        if form.is_valid():
            form.save()
            return redirect('teachers:class_list')
    else:
        form = AddClassForm(instance=student_class)
    return render(request,'edit_class.html',{'form':form,
                                             'student_class':student_class})

def add_stream(request):
    if request.method == 'POST':
        form = AddStreamForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teachers:stream_list')
    else:
        form = AddStreamForm()
    return render(request,'add_stream.html',{'form':form})

def edit_stream(request,stream_id):
    stream = get_object_or_404(Stream,id=stream_id)
    if request.method == 'POST':
        form = AddStreamForm(request.POST,instance=stream)
        if form.is_valid():
            form.save()
            return redirect('teachers:stream_list')
    else:
        form = AddStreamForm(instance=stream)
    return render(request,'edit_stream.html',{'form':form,
                                             'stream':stream})
def class_list(request):
    classes = Class.objects.prefetch_related('class_subjects__subject')
    return render(request,"class_list.html",{'classes':classes})

def stream_list(request):
    streams = Stream.objects.all()
    return render(request,'stream_list.html',{'streams':streams})

def delete_class(request,class_id):
    student_class = get_object_or_404(Class,id=class_id)
    if request.method == 'POST':
        student_class.delete()
        return redirect('teachers:class_list')

    return render(request,'delete_class.html',{'student_class':student_class})


def delete_stream(request,stream_id):
    stream = get_object_or_404(Stream,id=stream_id)
    if request.method == 'POST':
        stream.delete()
        return redirect('teachers:stream_list')

    return render(request,'delete_stream.html',{'stream':stream})

#subjects load fr teachers assignment
def load_subjects(request):
    class_id = request.GET.get('student_class')

    subjects = Subject.objects.none()

    if class_id:
        student_class = get_object_or_404(Class, id=class_id)

        subjects = Subject.objects.filter(
            levelsubject__level=student_class.education_level
        )

    return render(
        request,
        'teachers/partials/subject_options.html',
        {'subjects': subjects}
    )


                                             



                                             








   


# Create your views here.
