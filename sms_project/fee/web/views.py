from django.shortcuts import render,redirect,get_object_or_404
from students.models import Student
from fee.models import StudentFee,FeePayment,FeeList,FeeCategory
from django.db.models import Q
from fee.forms import PaymentForm ,FeeForm,AddFeeCategoryForm
from django.contrib.auth.decorators import login_required
from accounts.models import CustomUser
from django.contrib import messages
from django.urls import reverse
from grading.models import AcademicSetting
from fee.services import fee_reminder



def fee_list(request,feelist_id):
       
    feelist = get_object_or_404(FeeList,id = feelist_id)
    selected_class = request.GET.get('class')
    selected_stream = request.GET.get('stream')
    search_query = request.GET.get('search','')
    classes = Student.objects.values_list('student_class',flat=True).distinct()
    streams = Student.objects.values_list('stream',flat=True).distinct()
    
    filters = Q()
    if selected_class:
          filters &= Q(student_class = selected_class)
    if selected_stream:
          filters &= Q(stream = selected_stream)
    if search_query:
          filters &= (Q(first_name__icontains = search_query)|
                      Q(last_name__icontains = search_query)|
                      Q(admission_num__iexact = search_query))
    
    
    students= Student.objects.filter(filters)

    existing = StudentFee.objects.filter(fee_list=feelist).values_list('student_id',flat=True)
    new_students = students.exclude(id__in = existing)


    StudentFee.objects.bulk_create([StudentFee(
                   student=s,
                   fee_list=feelist,
                   )
                   for s in new_students])             
                  
    fees = StudentFee.objects.filter(fee_list=feelist,student__in=students).select_related('student','fee_amount','fee_paid')
    

    fee_lookup ={f"fee_{f.student.id}":f.fee_amount
                    for f in fees}

    
    if request.method == "POST":
          for student in students:
              key = f"fee_{student.id}"
              fee_amount = request.POST.get(key)
              if fee_amount is not None and fee_amount.strip() != "":
                   
                    StudentFee.objects.update_or_create(
                         student=student,
                         fee_list=feelist,
                         defaults={'fee_amount':fee_amount}
                         )   

          messages.success(request,"students fee amount updated succesfully")                       
          url = reverse('fees:fee_list',args=[feelist.id])
          return redirect(f"{url}?&class={selected_class or ''}&stream={selected_stream or ''}&search={search_query or ''}")
        
        
                                 

    context = {     'students':students,
                    'selected_class':selected_class,
                    'selected_stream':selected_stream,
                    'search_query':search_query,
                    'fees':fees,
                    'classes':classes,
                    'streams':streams,
                    'feelist':feelist,
                    'fee_lookup':fee_lookup,
                    }
    return render(request, 'fee_list.html',context)


def make_payment(request,student_id,feelist_id):
    student = get_object_or_404(Student, id = student_id)
    feelist = get_object_or_404(FeeList,id = feelist_id)
    fee_record = StudentFee.objects.filter(student = student ,fee_list=feelist).first()

    if request.method == 'POST':
         form = PaymentForm(request.POST)
         if form.is_valid():
              payment=form.save(commit=False)
              payment.student_fee = fee_record
              payment.student=student
              payment.save()
              
              payments = FeePayment.objects.filter(student_fee=fee_record)
              fee_record.fee_paid = sum(p.amount for p in payments)
              fee_record.save()

              return redirect('fees:fee_list',feelist_id=feelist.id)
    else:
       form = PaymentForm()
    context ={
          'form':form,
          'student':student,
          'feelist':feelist,
          'fee_record':fee_record,
          
    }
    return render(request, "make_payment.html",context)
         
   


def add_feelist(request,fee_category_id):
    
    fee_category=get_object_or_404(FeeCategory,id=fee_category_id)
    if request.method == 'POST':
          form = FeeForm(request.POST)
          if form.is_valid():
                form.save()
                return redirect('fees:list_storage',fee_category_id=fee_category.id)
    else:
         form = FeeForm()
    return render(request,'add_feelist.html',{'form':form,
                                              'fee_category':fee_category                                        
                                             })

def list_storage(request,fee_category_id):
     fee_category = get_object_or_404(FeeCategory, id=fee_category_id)
     fee_lists=FeeList.objects.filter(category=fee_category)
     search_query = request.GET.get('search','')
     filters =Q()

     filters &= Q(date__icontains = search_query)
     fee_lists = fee_lists.filter(filters)

     return render(request, 'list_storage.html',{'fee_lists':fee_lists,
                                                 'fee_category':fee_category})

@login_required
def student_fee(request):
     student = request.user.student
     fees = StudentFee.objects.filter(student=student).select_related('fee_list').order_by("-fee_list__date")

     context = {'student':student,
               'fees':fees}
     return render(request, 'student_fee.html',context)
def delete_feelist(request,feelist_id,fee_category_id):
     fee_category = get_object_or_404(FeeCategory,id=fee_category_id)
     feelist =get_object_or_404(FeeList,id=feelist_id)
     if request.method == 'POST' :
          feelist.delete()
          

          return redirect('fees:list_storage',fee_category_id=fee_category.id)
     return render(request,'feelist_delete.html',{'feelist':feelist,
                                                  'fee_category':fee_category})

def fee_category_list_fees(request):
     fee_categories = FeeCategory.objects.all()
     return render(request,'fee_category_list_fees.html',{'fee_categories':fee_categories})

def fee_category_list(request):
     fee_categories = FeeCategory.objects.all()
     settings = AcademicSetting.objects.first()
     context = {'fee_categories':fee_categories,
                'settings':settings}
     return render(request,'fee_category_list.html',context)


def add_fee_category(request):
     if request.method == 'POST':
          form = AddFeeCategoryForm(request.POST)
          if form.is_valid():
               form.save()
               return redirect("fees:fee_category_list")
     else:
          form = AddFeeCategoryForm()
     return render(request, 'add_fee_category.html',{'form':form})

def edit_fee_category(request,category_id):
     fee_category = get_object_or_404(FeeCategory,id=category_id)
     if request.method == 'POST':
          form = AddFeeCategoryForm(request.POST,instance = fee_category)
          if form.is_valid():
               form.save()
               return redirect("fees:fee_category_list")
     else:
          form = AddFeeCategoryForm(instance=fee_category)
     return render(request, 'edit_fee_category.html',{'form':form,
                                                      'fee_category':fee_category})


def delete_fee_category(request,fee_category_id):
     fee_category = get_object_or_404(FeeCategory,id=fee_category_id)
     if request.method == 'POST':
          fee_category.delete()
          return redirect('fees:list_storage',fee_category_id=fee_category.id)
     return render(request, 'delete_fee_category.html',{'fee_category':fee_category})

def send_fee_balance_reminder(request):

     students = Student.objects.all()

     for student in students:
          message = fee_reminder(student)
          phone = student.parent_phone




          
                


    
    


# Create your views here.
