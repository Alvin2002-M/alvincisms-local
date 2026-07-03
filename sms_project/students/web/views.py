from django.shortcuts import render ,redirect, get_object_or_404
from students.models import Student,EducationLevel,LevelSubject,ClassSubject
from students.forms import StudentForm ,StudentAdd
from django.db.models import Q
from django.contrib import messages
from students.forms import StudentUploadForm,EducationlevelForm
import pandas as pd
import io
from teachers.models import Class
from grading.models import AcademicSetting
from results.models import Subject
from django.db import transaction
from uuid import UUID


def student_list(request):
    settings = AcademicSetting.objects.first()

    selected_status = request.GET.get('status','active')
    selected_class = request.GET.get('student_class')
    selected_stream = request.GET.get('stream')
    search_query = request.GET.get('search','')

    students = Student.objects.all()

    if selected_status == 'active':
        students = students.filter(active = True)
    elif selected_status == 'inactive':
        students = students.filter(active=False)
    filters = Q()

    if selected_class:
        filters &= Q(student_class = selected_class)
    if selected_stream:
        filters &= Q(stream = selected_stream)
    if search_query:
        filters &=(Q(first_name__icontains = search_query)|
                   Q(last_name__icontains = search_query)|
                   Q(admission_num__icontains = search_query)|
                   Q(active__icontains = search_query)
        )
        

    students = students.filter(filters)  

    classes = Class.objects.all()
    streams = Student.objects.values_list('stream',flat=True).distinct()

    context = {'students': students,
               'classes': classes,
               'streams': streams,
               'selected_class': selected_class,
               'selected_stream': selected_stream,
               'search_query': search_query,
               'selected_status': selected_status,
               'filters':filters,
               'settings':settings}
    
    return render (request, 'students/student_list.html',context)
        
def student_create(request):
    if request.method =="POST":
        form = StudentAdd(request.POST)
        if form.is_valid():
            form.save()
            return redirect('students:student_list')
    else:
        form = StudentAdd()
    return render(request,'students/student_add.html',{'form':form})

def student_update(request,student_id):
    student = get_object_or_404(Student,id=student_id)
    if request.method =="POST":
        form= StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('students:student_list')
        
    else:
        form = StudentForm(instance = student)
    return render(request, 'students/student_edit.html',{'form':form})


def student_delete(request,student_id):
    student = get_object_or_404(Student,id=student_id)
    if request.method == "POST":
        student.active=False
        student.save()
        return redirect('students:student_list')
    return render(request,'students/student_confirm_delete.html',{'student':student})


def promote_students(request):
    if request.method=="POST":
        
        promotion_count = 0
        graduation_count = 0

        promotion_map={
            'Form 1':'Form 2',
            'Form 2':'Form 3',
            'Form 3':'Form 4',
            
        }

        students = Student.objects.filter(active = True)

        if not students.exists() :
            messages.error(request,"No students available for promotion!")
            return redirect('student_list')

        for student in students:
            current_class = student.student_class
            next_class = promotion_map.get(current_class)

            if next_class:
                student.student_class = next_class
                student.save()
                promotion_count += 1

            else:
                student.active = False
                student.save()
                graduation_count += 1

        messages.success(request,f"The school has promoted{promotion_count} students and graduated {graduation_count} students.")
        return redirect('students:student_list') 
    
    
def reactivate_student(request,student_id):
        student = get_object_or_404(Student,id=student_id)
        
        if request.method == "POST":
            if not student.active:
                student.active = True
                student.save()
                messages.success(request,f"{student.first_name}{student.last_name} has been activated")
            else:
                messages.info(request,f"{student.first_name}{student.last_name} is already active!")
            
        return redirect( 'students:student_list')    


def upload_students(request):
    if request.method == "POST":
        file = request.FILES['file']
        filename = file.name.lower()
        redirect('students:student_list')
        
            
        
        try:
            if file.name.endswith(".csv"):
                Data = pd.read_csv(io.TextIOWrapper(file,encoding="utf-8"))
            elif file.name.endswith(".xls",".xlsx"):
                Data = pd.read_excel(io.TextIOWrapper(file,encoding="utf-8"))
            else:
                messages.error(request,"unsupported format please use(.csv,.xls.xlsx)")
            

            classes = {c.name:c for c in Class.objects.all()}
            for _, row in Data.iterrows():
                class_name = row.get('student_class')
                student_class = classes.get(class_name)
        
                Student.objects.update_or_create(
                    admission_num = row.get('admission_num',''),
                    student_class = student_class,
                    defaults ={
                        'first_name':row.get('first_name',''),
                        'last_name':row.get('last_name',''),
                        'age':row.get('age',''),
                        'stream':row.get('stream',''),
                        'parent_phone':row.get('parent_phone',''),
                        'date_of_birth':row.get('date_of_birth',''),
                        'active':True,}
                     
                        
                    
                )
                                
            messages.success(request,"students uploaded successfully!")
            return redirect('students:student_list')
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            messages.error(request,f"Error processinr the file: {e}")
            return redirect('students:student_list')
        
    

def ed_list(request):
    settings = AcademicSetting.objects.first()
    ed_levels = EducationLevel.objects.prefetch_related('level_subjects__subject')

    context = {'ed_levels':ed_levels,
               'settings':settings}

    return render(request,'students/ed_list.html',context)

def add_edlevel(request):

    if not Subject.objects.exists():
        messages.warning(
            request,
            "No subjects found. Please create subjects before adding Education Levels."
        )
        return redirect("results:subjects_list")

    if request.method == 'POST':
        form = EducationlevelForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    level=form.save()

                    subjects = form.cleaned_data["subjects"]

                    LevelSubject.objects.bulk_create([LevelSubject(
                        level = level,subject=s
                    )
                    for s in subjects])

                messages.success(request,"Education level created successfully")
                return redirect("students:ed_list")
            except Exception as e:
                messages.error(request,"something went wrong check subjects")
    else:
        form = EducationlevelForm()

    return render(request, "students/add_edlevel.html",{'form':form})

def delete_edlevel(request,edlevel_id):
    ed_level = get_object_or_404(EducationLevel,id=edlevel_id)
    settings = AcademicSetting.objects.first()

    if request.method == "POST":
        ed_level.delete()

        return redirect("students:ed_list")
    
    context = {"ed_level":ed_level,
               "settings":settings}
    
    return render(request, "students/edlevel_delete.html",context)

def edit_edlevel(request,edlevel_id):
    ed_level = get_object_or_404(EducationLevel,id=edlevel_id)
    settings =AcademicSetting.objects.first()

    if request.method == "POST":
        form = EducationlevelForm(request.POST,instance = ed_level)
        if form.is_valid():
            try:
               with transaction.atomic():
                   level = ed_level

                   subjects = form.cleaned_data['subjects']
                   LevelSubject.objects.update([LevelSubject(
                       level = level,subject = s
                   )
                       for s in subjects
                   ])
               messages.success(request,"Education level updated successfully")
               return redirect("students:ed_list")
            except Exception as e:
                messages.error(request,"Something went wrong please try again")
    else:
        form = EducationlevelForm(instance = ed_level)
    context = {"form":form,
               "settings":settings,
               "ed_level":ed_level}

    return render(request,"students/edit_edlevel.html",context)





 
            

             
            
        
        



        


    
       
    
        

# Create your views here.
