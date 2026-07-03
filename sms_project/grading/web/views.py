from django.shortcuts import render,redirect,get_object_or_404
from results.models import AssessmentResults,Subject,Exam,AssessmentType
from grading.models import AcademicSetting,GradeBoundary,LevelBoundary
from students.models import Student
from grading.forms import AcademicSettingsForm,LevelBoundaryForm,GradeBoundaryForm,AddAssessmentForm
from collections import Counter
from django.contrib import messages



def academic_settings(request):

    settings = AcademicSetting.objects.first()

    if request.method == "POST":

        form = AcademicSettingsForm(request.POST, instance=settings)

        if form.is_valid():
            form.save()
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
    assessments = AssessmentType.objects.all()
    return render(request, 'grading/assessment_list.html',{'assessments':assessments})

def delete_assessment(request,assessment_id):
    assessment = get_object_or_404(AssessmentType,id = assessment_id)
    if request.method == "POST":
        assessment.delete()
        messages.info(request,"assessment deleted susccessfully")
        return redirect ("grading:assessment_list")
    
    return render(request,"grading/delete_assessment.html")

def edit_assessment(request,assessment_id):
    assessment = get_object_or_404(AssessmentType,id=assessment_id)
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
