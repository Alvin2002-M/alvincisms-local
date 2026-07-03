from django.shortcuts import render,redirect,get_object_or_404
from students.models import Student
from django.contrib import messages
from attendance.models import Attendance,Attlist,Status
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from students.models import Student
from django.urls import reverse
from attendance.forms import AttForm
from teachers.models import ClassTeacher


def attendance_list(request,attlist_id):
    students = Student.objects.all()
    statuses = Status.objects.all()
    selected_class = request.GET.get('class')
    selected_stream = request.GET.get('stream')
    search_query = request.GET.get('search','')
    attlist = get_object_or_404(Attlist, id=attlist_id)
    classes = Student.objects.values_list('student_class', flat = True).distinct()
    streams = Student.objects.values_list('stream', flat = True).distinct()
    selected_status = None
    selected_status_id = request.POST.get('status') or request.GET.get('status')
    if selected_status_id:
        selected_status = get_object_or_404(Status,id =selected_status_id)
    



    filters = Q()

    if selected_class:
        filters &= Q(student_class = selected_class) 
    if selected_stream:
        filters &= Q(stream = selected_stream)
    if search_query:
        filters &= (
            Q(first_name__icontains = search_query)|
            Q(last_name__icontains = search_query)|
            Q(admission_num__iexact = search_query)
        )

    students = students.filter(filters).distinct()

    
        
    attendances = Attendance.objects.filter(student__in = students,attlist=attlist).select_related('student','attlist')
    

         
    attend_dict ={att.student.id:att.status.id
                  for att in attendances
                  if att.student is not None and att.status is not None}
    
    
    
    
    
    if request.method == "POST": 
        
        for student in students:
               status_id = request.POST.get(f"tick_{student.id}")
               if status_id:
                 status = get_object_or_404(Status,id = status_id)


                 Attendance.objects.update_or_create(
                    student = student,
                    attlist=attlist,
                    defaults={'status':status ,
                              'tick':1}
                )
        url = reverse('attendance:attendance_list',args=[attlist.id]) 
        return redirect(f"{url}?&class={selected_class or""}&stream={selected_stream or""}&search={search_query or""}")


                                     
    
    context = {
        'selected_class':selected_class,
        'selected_stream':selected_stream,
        'search_query':search_query,
        'students':students,
        'attlist':attlist,
        'classes':classes,
        'streams':streams,
        'statuses':statuses,
        'attend_dict':attend_dict,
        'attendances':attendances,
        'selected_status_id':selected_status_id,
        'selected_status':selected_status
        }
    return render(request, 'attendance/attendance_list.html',context)


def student_attendance(request):
    student = request.user.student

    student_attendance = Attendance.objects.filter(student = student).select_related('attlist','status').order_by('-attlist__date')
    context = {'student':student,
               'student_attendance':student_attendance}
    return render(request, 'attendance/student_attendance.html',context)

def att_storage(request):
    attlists = Attlist.objects.all()

    filters = Q()
    search_query = request.GET.get('search','')
    if search_query:
          filters &= Q(date__icontains=search_query)
    attlists = Attlist.objects.filter(filters)

    return render(request, 'attendance/att_storage.html',{'attlists':attlists,
                                                          'search_query':search_query}

                 )

def class_admin_att_storage(request,class_teacher_id):
    class_teacher = get_object_or_404(ClassTeacher,id=class_teacher_id)
    attlists = Attlist.objects.all()
    search_query = request.POST.get('search','')

    if search_query:
        attlists = attlists.filter(Q(date__icontains = search_query)|
                                   Q(term__icontains = search_query)|
                                   Q(year__icontains = search_query))
    return render(request, 'attendance/class_admin_att_storage.html',{'attlists':attlists,
                                                              'search_query':search_query,
                                                           'class_teacher':class_teacher})

@login_required
def class_att_storage(request):
    class_teacher =get_object_or_404(ClassTeacher,user=request.user)
    attlists = Attlist.objects.all()
    search_query = request.POST.get('attlist')
    if search_query:
        attlists =attlists.filter(Q(name__icontains = search_query)|
                                  Q(data__iexact = search_query))
    return render(request, 'attendance/class_att_storage.html',{'attlists':attlists,
                                                     'search_query':search_query,
                                                     'class_teacher':class_teacher})
def add_attlist(request):
    if request.method == 'POST':
        form = AttForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("attendance:att_storage")
    else:
       
       form = AttForm()
    return render(request,"attendance/add_attlist.html",{'form':form})

@login_required
def class_attendance(request,attlist_id):
    class_teacher = get_object_or_404(ClassTeacher,user=request.user)
    attlist = get_object_or_404(Attlist,id=attlist_id)
    status = Status.objects.all()


    students = Student.objects.filter(student_class=class_teacher.class_assigned,stream = class_teacher.stream)
    attendance = Attendance.objects.filter(student__in=students,attlist=attlist).select_related('student','attlist')


    attend_dict = {att.student.id:att.status.id
                   for att in attendance
                   if att.student is not None and att.status is not None}

    if request.method == 'POST':
        for student in students:
             status_id = request.POST.get(f'tick_{student.id}') 

             if status_id:
                 status = get_object_or_404(Status,id=status_id)

                 Attendance.objects.update_or_create(
                     student = student,
                     attlist = attlist,
                     defaults={'status':status,'tick':1}
                 )
                 
        return redirect('attendance:class_attendance',attlist.id)
    context = {'class_teacher':class_teacher,
               'attlist':attlist,
               'students':students,
               'attendance':attendance,
               'attend_dict':attend_dict,
               'status':status}
    
    return render(request,'attendance/class_attendance.html',context)


def class_admin_attendance(request,attlist_id,class_teacher_id):
    class_teacher = get_object_or_404(ClassTeacher,id=class_teacher_id)
    attlist = get_object_or_404(Attlist,id=attlist_id)
    statuses = Status.objects.all()


    students = Student.objects.filter(student_class=class_teacher.class_assigned,stream = class_teacher.stream)
    attendance = Attendance.objects.filter(student__in=students,attlist=attlist).select_related('student','attlist')


    attend_dict = {att.student.id:att.status.id
                   for att in attendance
                   if att.student is not None and att.status is not None}

    if request.method == 'POST':
        for student in students:
             status_id = request.POST.get(f'tick_{student.id}') 

             if status_id:
                 status = get_object_or_404(Status,id=status_id)

                 Attendance.objects.update_or_create(
                     student = student,
                     attlist = attlist,
                     defaults={'status':status,'tick':1}
                 )
                 
        return redirect('attendance:class_admin_attendance',attlist_id=attlist.id,class_teacher_id=class_teacher.id)
    context = {'class_teacher':class_teacher,
               'attlist':attlist,
               'students':students,
               'attendance':attendance,
               'attend_dict':attend_dict,
               'statuses':statuses}
    
    return render(request,'attendance/class_admin_attendance.html',context)





          
    

   # Crea
   # te your views shere.
