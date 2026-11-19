from django.shortcuts import render,redirect,get_object_or_404
from results.models import AssessmentResults,Subject,Exam,Assessment
from grading.models import AcademicSetting,GradeBoundary,LevelBoundary
from students.models import Student,EducationLevel
from grading.forms import AcademicSettingsForm,LevelBoundaryForm,GradeBoundaryForm,AddAssessmentForm
from collections import Counter
from django.contrib import messages
from teachers.models import Stream,Class



def academic_settings(request):

    settings = AcademicSetting.objects.first()

    if request.method == "POST":

        form = AcademicSettingsForm(request.POST, instance=settings)

        if form.is_valid():
            form.save(commit=False)

            subject_count = form.cleaned_data["expected_subjects"]
            stream_count = form.cleaned_data["expected_streams"]
            level_count = form.cleaned_data["expected_levels"]
            class_count = form.cleaned_data["expected_classes"]

            #create subjects

            subjects = {}
            subject_names = request.POST.getlist("subjects")
            for index,subject_name in enumerate(subject_names,start=1):
                code = request.POST.get(f"subject_{index}_code")

                subject = Subject.objects.create(
                    name = subject_name,
                    code = code
                )

                subjects[index] = subject

            #create levels

            levels = {}
            level_names = request.POST.getlist("levels")

            for index,level_name in enumerate(level_names,start=1):

                level = EducationLevel.objects.create(name=level_name)   

                selected = request.POST.getlist(f"level_{index}_subject")

                level.subjects.set(subjects[key]
                                   for key in selected)
                levels[index] = level

            #create classes

            classes ={}
            class_names = request.POST.get("classes")

            for class_index,class_name in enumerate(class_names,start=1):

                level_index = request.POST.get(f"class_{index}_level")

                level = levels.get(int(level_index))

                next = request.POST.get(f"next_class_{index}")

                class_obj = Class.objects.create(name = class_name,
                                                 education_level = level,
                                                 next_class = next)

                classes[class_index] = class_obj

            for class_index,class_obj in classes.items():

                for stream_index in range(1,stream_count+1):
                    stream_name = request.POST.get(f"stream_{stream_index}")
                    if not stream_name:
                        continue

                    Stream.objects.create(
                        name = stream_name,
                        student_class = class_obj
                    )




            messages.success(request,"The school settings was successfuly done")

            return redirect("grading:academic_settings_list")

    else:
        form = AcademicSettingsForm(instance=settings)

    return render(request, "grading/academic_settings.html", {"form": form})

def academic_settings_list(request):
    settings = AcademicSetting.objects.first()
    return render(request, 'grading/academic_settings_list.html',{'settings':settings})


def add_level_boundary(request):
    if request.method == 'POST':
        form = LevelBoundaryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('grading:level_boundary_list')
            
    else:
         form = LevelBoundaryForm()
    return render(request, "grading/add_level_boundary.html",{'form':form})

def add_grade_boundary(request):

    if request.method == 'POST':
        form = GradeBoundaryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('grading:grade_boundary_list')
    else:
        form = GradeBoundaryForm()
    return render(request, "grading/add_grade_boundary.html",{'form':form})

    



def boundary_list(request):
    settings = AcademicSetting.objects.first()
    if settings.curriculum_type == 'cbc':
        return redirect('grading:level_boundary_list')
    elif settings.curriculum_type == '844':
        return redirect('grading:grade_boundary_list')
    else:
        messages.info(request, 'please select a curricullum type to add or view a score boundary')
        return redirect('grading:academic_settings')
        
            


def level_boundary_list(request):
    level_boundaries = LevelBoundary.objects.all()

    return render(request, 'grading/level_boundary_list.html',{'level_boundaries':level_boundaries} )

def grade_boundary_list(request):
    grade_boundaries = GradeBoundary.objects.all()
    return render(request,'grading/grade_boundary_list.html',{'grade_boundaries':grade_boundaries})

def settings(request):
    return render(request, 'grading/settings.html')

def add_assessment(request):
    if request.method == 'POST':
        form = AddAssessmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('grading:assessment_list')
    else:
        form = AddAssessmentForm()
    return render(request, 'grading/add_assessment.html',{'form':form})

def assessment_list(request):
    assessments = Assessment.objects.all()
    return render(request, 'grading/assessment_list.html',{'assessments':assessments})

def delete_assessment(request,assessment_id):
    assessment = get_object_or_404(Assessment,id = assessment_id)
    if request.method == "POST":
        assessment.delete()
        messages.info(request,"assessment deleted susccessfully")
        return redirect ("grading:assessment_list")
    
    return render(request,"grading/delete_assessment.html")

def edit_assessment(request,assessment_id):
    assessment = get_object_or_404(Assessment,id=assessment_id)
    if request.method == "POST":
        form = AddAssessmentForm(request.post,instance=assessment)
        if form.is_valid():
            form.save()
            messages.success(request,"Assessment edited successfully")
    else:
        form = AddAssessmentForm(instance = assessment)
    return render(request,"grading/edit_assessment.html",{'form':form})

        
def fee_settings(request):
    return render(request,"grading/fee_settings.html")

def result_settings(request):
    return render(request, 'grading/result_settings.html')

def results_settings_view(request):
    return render(request, 'grading/view_results_settings.html')

def delete_level(request,level_id):
    level = get_object_or_404(LevelBoundary,id=level_id)
    if request.method == 'POST':
        level.delete()
        return redirect('grading:level_boundary_list')
    return render(request, 'grading/delete_level.html',{'level':level})

def delete_grade(request,grade_id):
    grade = get_object_or_404(GradeBoundary,id=grade_id)
    if request.method == 'POST':
        grade.delete()
        return redirect('grading:grade_boundary_list')
    return render(request, 'grading/delete_grade.html',{'grade':grade})

def edit_level_boundary(request,level_id):
    level = get_object_or_404(LevelBoundary,id=level_id)
    if request.method == 'POST':
        form = LevelBoundaryForm(request.POST,instance=level)
        if form.is_valid():
            form.save()
            return redirect('grading:level_boundary_list')
    else:
        form = LevelBoundaryForm(instance=level)
    return render(request ,'grading/edit_level.html',{'form':form,
                                                      'level':level})

def edit_grade_boundary(request,grade_id):
    grade = get_object_or_404(GradeBoundary,id=grade_id)
    if request.method == 'POST':
        form = GradeBoundaryForm(request.POST,instance=grade)
        if form.is_valid():
            form.save()
            return redirect('grading:grade_boundary_list')
    else:
        form = GradeBoundaryForm(instance=grade)
    return render(request ,'grading/edit_grade.html',{'form':form,
                                                      'grade':grade})



    
# Create your views here.
