from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from accounts.decorators import role_required
from accounts.forms import UserRegisterForm
from django.contrib.auth import authenticate,login,logout
from accounts.models import CustomUser
from students.models import Student
from django.contrib import messages
from teachers.models import Teacher,ClassTeacher
from accountant.models import Accountant
from accounts.models import Staff
from license.services import license_status
from sync.models import SyncLog,SyncQueue
from sync.web.views import trigger_sync
from message.models import SmsLogs,SmsAccount,LogDelivery





def home(request):
    
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username,password=password)
        if user:
            login(request,user)
            if user.role == 'student':
                return redirect("accounts:student_dashboard")
            elif user.role == 'teacher':
                return redirect("accounts:teacher_dashboard")
            elif user.role == 'accountant':
                return redirect("accounts:accountant_dashboard")
            #elif user.role == 'class_teacher':
            else:
                return redirect("accounts:class_teacher_dashboard")
            
        else:
            return render(request, 'accounts/home.html',{'error':'invalid credentials'})
    return render(request, 'accounts/home.html')

def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
                 role = form.cleaned_data["role"]
                 password = form.cleaned_data["password1"]

                 if role == "student":
                      admission_num = form.cleaned_data["admission_num"]
                      username = admission_num
                                             
                      try:
                          student = Student.objects.get(admission_num=username)
                      except Student.DoesNotExist:
                          messages.error(request, "No student found wit that admission number")
                          return render(request, "accounts/register.html",{'form':form
                                                                          })
                      if student.user:
                          messages.error(request,"this student already have an account")
                          return render(request,"accounts/register.html",{"form":form
                                                                          })
                      user = CustomUser.objects.create_user(
                          username=username,
                          role=role
                      )
                      user.set_password(password)
                      user.save()

                      student.user = user
                      student.save

                      messages.success(request,"student registered successfully")
                      return redirect("accounts:home")
                 else:
                      staff_no = form.cleaned_data["staff_no"]
                      username = staff_no

                      if CustomUser.objects.filter(username=username).exists():
                          messages.error(request,"Staff with that username exists")
                          return render(request,"accounts/register.html",{"form":form
                                                                          })


                      user = CustomUser.objects.create_user(
                          username=username,
    
                          role=role
                      )
                      user.set_password(password)
                      user.save()
                          
                      staff = Staff.objects.create(
                                         staff_no=staff_no,
                                         user = user,
                                         position=role
                                                    
                                        )

                      

                      messages.success(request,f'{role} registered successfully')
                      return redirect('accounts:home')
             
    else:
        form = UserRegisterForm()
    return render(request, 'accounts/register.html',{'form':form,
                                                     })



    

            
    


@login_required
@role_required('student')
def student_dashboard(request):
    return render(request, 'accounts/student_dashboard.html')

@login_required
@role_required('teacher')
def teacher_dashboard(request):
    status = license_status()
    pending = SyncQueue.objects.filter(status = "PENDING").count()
    log = SyncLog.objects.order_by("-started_at").first()

    context = {"licence_status":status,
               "pending_count":pending,
               "last_sync":log}
    
    return render(request, 'accounts/teachers_dashboard.html',context)

@login_required
@role_required('class_teacher')
def class_teacher_dashboard(request):
    class_teacher = get_object_or_404(ClassTeacher,user=request.user)
    status = license_status()
    pending = SyncQueue.objects.filter(status = "PENDING").count()
    log = SyncLog.objects.order_by("-started_at").first()

    context = {"licence_status":status,
               "pending_count":pending,
               "last_sync":log,
               "class_teacher":class_teacher}
    return render(request, 'accounts/class_teacher_dashboard.html',context)

@login_required
@role_required('accountant')
def accountant_dashboard(request):
    status = license_status()
    pending = SyncQueue.objects.filter(status = "PENDING").count()
    log = SyncLog.objects.order_by("-started_at").first()

    context = {"licence_status":status,
               "pending_count":pending,
               "last_sync":log}
    return render(request, 'accounts/accountant_dashboard.html',context)


def admin_dashboard(request):
    status = license_status()
    pending = SyncQueue.objects.filter(status = "PENDING").count()
    log = SyncLog.objects.order_by("-started_at").first()
    sms_log = SmsLogs.objects.order_by("-started_at").first()
    delivery = LogDelivery.objects.order_by("-started_at").first()
    sms_account = SmsAccount.objects.first()

    context = {"licence_status":status,
               "pending":pending,
               "log":log,
               "sms_log":sms_log,
               "delivery":delivery,
               "sms_account":sms_account}
    return render(request, 'accounts/admin_dashboard.html',context)

def trigger_sync_view(request):
    try:
        trigger_sync(request)
        messages.success(request,"synchronization started successfully")
        return render(request,"accounts/sync_data.html")
        
    except Exception as e:
        messages.error(request,f"synchronization has failed :  {str(e)}")
        return render(request,"accounts/sync_data.html")
        

    

 
       

         
    







# Create your views here.
