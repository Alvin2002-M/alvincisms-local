from django.shortcuts import render ,redirect, get_object_or_404
from students.models import Student,EducationLevel,LevelSubject,ClassSubject,AdmissionSettings
from students.forms import StudentForm ,StudentAdd
from django.db.models import Q
from django.contrib import messages
from students.forms import StudentUploadForm,EducationlevelForm
import pandas as pd
import io
from teachers.models import Class,Stream
from grading.models import AcademicSetting
from results.models import Subject
from django.db import transaction
from uuid import UUID
from django.core.paginator import Paginator
from students.services import generate_next_number,generate_admission_numbers

def student_list(request):
    settings = AcademicSetting.objects.first()

    selected_status = request.GET.get('status','active')
    selected_class = request.GET.get('class')
    selected_stream = request.GET.get('stream')
    search_query = request.GET.get('search','')

    students = Student.objects.all()

    if selected_status == 'active':
        students = students.filter(active = True)
    elif selected_status == 'inactive':
        students = students.filter(active=False)


    if selected_class:
        students = students.filter(student_class = selected_class)
    if selected_stream:
        students = students.filter(stream = selected_stream)
    if search_query:
        students = students.filter(Q(name__icontains = search_query)|
                                   Q(admission_num__iexact =search_query)
                                   )
                   
                         
    
    paginator = Paginator(students,50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number) 

    classes = Class.objects.all()
    streams = Stream.objects.all()


    context = {'students': students,
               'page_obj':page_obj,
               'classes': classes,
               'streams': streams,
               'selected_class': selected_class,
               'selected_stream': selected_stream,
               'search_query': search_query,
               'selected_status': selected_status,
               'settings':settings}
    if request.headers.get("HX-Request"):
        return render(request, "students/partials/student_table.html",context)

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

        students = Student.objects.filter(active = True)

        if not students.exists() :
            messages.error(request,"No students available for promotion!")
            return redirect('student_list')

        for student in students:
            current_class = student.student_class
            next_class = current_class.next_class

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
                messages.success(request,f"{student.first_name} {student.last_name} has been activated")
            else:
                messages.info(request,f"{student.first_name} {student.last_name} is already active!")
            
        return redirect( 'students:student_list')    


def upload_students(request):
    if request.method == "GET":
        return render(
            request, "students/upload_students.html"
        )

    if request.method == "POST":

        file = request.FILES.get("file")

        if not file:
            messages.error(request, "Please upload a csv or excel file")
            return redirect("students:student_list")

        file_name = file.name.lower()

        try:
            if file_name.endswith(".csv"):
                data = pd.read_csv(io.TextIOWrapper(file,encoding="UTF-8"))
            elif file_name.endswith(["xls","xlsx"]):
                data = pd.read_excel(file)
            else:
                messages.error(request "Unsupported file format.Please upload a cvs or excel file")
                return redirect("students:student_list")

            data.columns = [str(column).strip() for
                             column in data.columns]

            columns = data.columns.to_list()

            #storing sessions for data and the columns

            request.session("student_import_data") = data.to_json(
                orient="records",
                format = "iso"
            )

            request.session("student_import_columns") = columns

            return redirect("students:students_column_mapping")
        except Exception as e:
            error = str(e)
            messages.error(request f"Error processing the file: {error}")
            return redirect("students:student-list")




def students_column_mapping(request):
     admission_config= AdmissionSettings.objects.first()
     
     first_time = admission_config is None

     data_json = request.session.get("student_import_data")
     columns = request.session.get("student_import_columns")
     
     mapping = {}
               
     errors = []
             
     
     if not data_json or not columns:
              messages.error(request,"Your import section has expired please import the file again")
              return redirect("students:student_list")
     

     if request.method == "GET":

          if first_time:
               prefix = "ADM"
               digits = 4
               separator = "/"
               next_number = 1
          else:
             prefix = admission_config.prefix
             digits = admission_config.digits
             separator = admission_config.separator
             next_number = generate_next_number(prefix) 

          return render(
                 request,
                "students/student_import_mapping.html",
                { 
                  "columns":columns,
                  "prefix": prefix,
                  "digits": digits,
                  "separator": separator,
                  "next":next_number,
                  "first_time": first_time,
                }
            )
     

    

     if request.method == "POST":

        admission_num = request.POST.get("admission_num")

        prefix = admission_config.prefix if admission_config else ""
        digits = admission_config.digits if admission_config else ""
        separator = admission_config.separator if admission_config else "/"
        next_number = generate_next_number(prefix) if admission_config else 1

        if admission_num == "__GENERATE__":

             if first_time:
                prefix = request.POST.get("prefix", "").strip()
                digits = request.POST.get("dig", "").strip()

             
                if not prefix:
                   errors.append("Prefix is required.")

                if not digits:
                   errors.append("Digits are required.")
                else:
                    try:
                      digits = int(digits)
                    except ValueError:
                        errors.append("Digits must be a number.")

                if errors:
                    return render(
                      request,
                     "students/student_import_mapping.html",
                    {
                       "columns": columns,
                       "errors": errors,
                       "mapping": mapping,
                       "prefix": prefix,
                       "digits": digits,
                       "separator": "/",
                       "next": 1,
                       "first_time": first_time,
                    }
                    )

                admission_config = AdmissionSettings.objects.create(
                   prefix=prefix,
                   digits=digits,
                   separator="/"
                )

             prefix = admission_config.prefix
             digits = admission_config.digits
             separator = admission_config.separator

             next_number = generate_next_number(prefix)


        mapping = {
                "admission_num" : request.POST.get("admission_num"),
                "name" : request.POST.get("name"),
                "student_class":request.POST.get("student_class"),
                "stream":request.POST.get("stream"),
                "age":request.POST.get("age"),
                "parent_phone":request.POST.get("parent_phone"),
                "status":request.POST.get("status"),
                "date_of_birth":request.POST.get("date_of_birth"),
                "admission_date":request.POST.get("admission_date"),
                "gender":request.POST.get('gender'),
                "parent_relationship":request.POST.get('parent_relationship'),
                "medical_notes":request.POST.get('medical'),
                "special_needs":request.POST.get('special'),
                "home_area":request.POST.get('home_area'),
                "alternative_phone":request.POST.get('alt_phone')
        }

    

        required_fields = {
             "name":"Name",
             
        }
    
        for field ,label in required_fields.items():
            if not mapping[field] or mapping[field] == "Not Available":
                errors.append(f"The {label} must be mapped")

        for field,column in mapping.items():
            if(column and column not in ["Not Available","__GENERATE__"] and column not in columns):
              errors.append(f"the selected {column} does not exist")

        
         
        selected_columns = [column
                 for column in mapping.values()
                 if column and column not in ["Not Available","__GENERATE__"]]

        if len(selected_columns) != len(set(selected_columns)):
            errors.append("The same spreadsheet column cannnot be mapped to multiple fields")
     


        if errors:
            return render(request, "students/student_import_mapping.html",{
                 "columns":columns,
                 "errors":errors,
                 "mapping":mapping,
                 "next":next_number,
                 "prefix":prefix,
                 "separator":separator,
                 "digits":digits,
                 "first_time":first_time
            })


        

        if admission_num == "__GENERATE__":
            admission_settings = {
                  "year": request.POST.get("year"),
                  "start_number": request.POST.get("start_number"),
                  "prefix": prefix,
                  "digits": digits,
                  "separator": separator,
            }

            request.session["admission_settings"] = admission_settings

        else:
        
            request.session.pop("admission_settings",None)

        print("ERRORS:", errors)
        print("MAPPING:", mapping)            
        print(
             "ADMISSION SETTINGS:",
              request.session.get("admission_settings")
             )

    
        request.session["student_import_mapping"] = mapping

        print("ABOUT TO REDIRECT TO PREVIEW")

        return redirect("students:students_preview")
   

def students_preview(request):

    data_json = request.session.get("student_import_data")
    mapping = request.session.get("student_import_mapping")
   

    if not data_json or not mapping :
        messages.error(request,"Import session expired.Please upload the file again")
        return redirect("students:student_list")

    try:
        data = pd.read_json(io.StringIO(data_json))
    except Exception as e:
        error = str(e)

        messages.error(request,f"Unable to read imported data: {error}")
        return redirect("students:student_list")

    admission_settings = request.session.get("admission_settings")

    if mapping.get("admission_num") == "__GENERATE__":

      if not admission_settings:
            messages.error(
            request,
            "Admission number settings are missing."
            )
            return redirect("students:student_list")

      year = admission_settings["year"]
      start_number = int(admission_settings["start_number"])
      digits = admission_settings["digits"]
      prefix = admission_settings["prefix"]
      separator = admission_settings["separator"]
    

    classes = {
        str(c.name).strip():c for c in Class.objects.all()
    }

    streams = {
        str(s.name).strip():s for s in Stream.objects.all()
    }


    preview = []
    

    for field,column in mapping.items():
        if  column and column == "Not Available":
            mapping[field] = None

    if mapping["admission_num"] == "__GENERATE__":
        generated_numbers = generate_admission_numbers(
            year,
            prefix,
            start_number,
            digits,
            data
        )

        data["generated_admission_numbers"] = generated_numbers

        mapping["admission_num"] = "generated_admission_numbers"

    for index,row in data.iterrows():
        row_number = index + 2

        admission_num = ""
        if mapping["admission_num"]:
            value = row.get(mapping["admission_num"])

            if  pd.notna(value):
                 admission_num= str(value).strip()

        name = ""
        if mapping["name"]:
            value = row.get(mapping["name"])

            if pd.notna(value):
                name = str(value).strip()

        row_errors = []

        if not admission_num:
            row_errors.append("missing admission number")

        if not name :
            row_errors.append("missing name")


        student_class = None
        class_name = ""
        if mapping["student_class"]:
            value = row.get(mapping["student_class"])



            if pd.notna(value):
                class_name = str(value).strip()

                
        if class_name:
            student_class = classes.get(class_name)

        

        stream = None
        stream_name = ""
        if mapping["stream"]:
            value = row.get(mapping["stream"])

            if pd.notna(value):
                stream_name = str(value).strip()

                if stream_name:
                    stream = streams.get(stream_name)

                    

        age = None
        if mapping["age"]:
             value = row.get(mapping["age"])

             if pd.notna(value):
                 try:
                     age= int(float(value))
                 except:
                     age = None

        parent_phone = ""
        if mapping["parent_phone"]:
             value = row.get(mapping["parent_phone"])

             if pd.notna(value):
                 parent_phone = str(value).strip()

        date_of_birth = None

        if mapping["date_of_birth"]:
            value = row.get(mapping["date_of_birth"])

            if pd.notna(value):
                try:
                    date_of_birth = pd.to_datetime(value).date()
                except:
                    date_of_birth = None

        admission_date = None
        if mapping["admission_date"]:
            value = row.get(mapping["admission_date"])

            if pd.notna(value):
                try:
                    admission_date = pd.to_datetime(value).date()
                except:
                    admission_date = None

        existing_student = None

        if admission_num:

            existing_student = Student.objects.filter(admission_num = admission_num).first()

        if existing_student:
            status = "Existing"

        elif row_errors:
            status = "Error"

        else:
            status = "New"

        preview.append({
            "row_number":row_number,
            "admission_num":admission_num,
            "name":name,
            "student_class":student_class.name if student_class else "",
            "stream":stream.name if stream else "",
            "age":age,
            "date_of_birth":date_of_birth,
            "admission_date":admission_date,
            "parent_phone":parent_phone,
            "status":status

        })


    


    
    request.session["student_import_data"] = data.to_json(
        orient="records",
        date_format="iso"
    )
    request.session["student_import_mapping"] = mapping


    return render(request,"students/students_preview.html",{
        "preview":preview,
        "total":len(preview),
        "new_count":sum(1
                        for x in preview
                        if x["status"] == "New"),
        "existing_count":sum(1
                             for x in preview
                             if x["status"] == "Existing"),
        "error_count":sum(
            1
            for x in preview 
            if x["status"] == "Error"
        )

    })

def student_create_import(request):

    data_json = request.session.get("student_import_data")
    mapping = request.session.get("student_import_mapping")
    admission_settings = request.session.get("admission_settings")

    if not data_json or not mapping :
        messages.error(request,"Your import session has expired .please upload the file agsin")
        return redirect("students:student_list")

    skipped_count = 0
    created_count = 0
    updated_count = 0

    try:

         data = pd.read_json(io.StringIO(data_json))

    except Exception as e:
        error = str(e)

        messages.error(request,f"Unable to read imported data : {error}")
        return redirect("students:student_list")

    for field,column in mapping.items():
        if column and column == "Not Available":
            mapping[field] = None


    classes = {c.name:c for c in Class.objects.all()}
    streams = {s.name:s for s in Stream.objects.all()}

    for _,row in data.iterrows():

        # Admission number
        value = row.get(mapping["admission_num"])

        if pd.isna(value):
            skipped_count += 1
            continue
        admission_num = str(value).strip()

        if not admission_num:
            skipped_count += 1
            continue

        #Name

        value = row.get(mapping["name"])


        if pd.isna(value):
            skipped_count += 1
            continue

        name = str(value).strip()

        if not name:
            skipped_count += 1
            continue

        #student_class

        student_class = None
        if mapping["student_class"]:

            value = row.get(mapping["student_class"])

            if pd.notna(value):
                class_name = str(value).strip()
                if class_name:
                    student_class = classes.get(class_name)

        #STREAM
        stream = None 
        if mapping["stream"]:
            value = row.get(mapping["stream"])

            if pd.notna(value):
                stream_name = str(value).strip()
                if stream_name:
                    stream = streams.get(stream_name)

        #PARENT PHONE
        parent_phone = ''
        if mapping["parent_phone"]:
            value = row.get(mapping["parent_phone"])

            if pd.notna(value):
                parent_phone = str(value).strip()


        #AGE
        age = None
        if mapping["age"]:
            value = row.get(mapping["age"])

            try:
                age = int(float(value))

            except: 
                age = None

        #Admission Date
        admission_date = None

        if mapping["admission_date"]:
            value = row.get(mapping["admission_date"])

            try:
                admission_date = pd.to_datetime(value).date()
            except:
                admission_date = None

        #DATE OF BIRTH
        date_of_birth = None

        if mapping["date_of_birth"]:
            value = row.get(mapping["date_of_birth"])

            try:
                date_of_birth = pd.to_datetime(value)
            except:
                date_of_birth = None

        #create home area
        home_area = ''
        if mapping["home_area"]:
            value = row.get(mapping["home_area"])
            if pd.notna(value):
                home_area = str(value).strip()

        #create special needs
        special_needs = ''
        if mapping["special_needs"]:
            value = row.get(mapping["special_needs"])
            if pd.notna(value):
                special_needs = str(value).strip()

        #create medical_notes
        medical_notes = ''
        if mapping["medical_notes"]:
            value = row.get(mapping["medical_notes"])
            if pd.notna(value):
                medical_notes = str(value).strip()

        #create Parent relationship
        parent_relationship = ''

        if mapping["parent_relationship"]:
            value = row.get(mapping["parent_relationship"])
            if pd.notna(value):
                parent_relationship = str(value).strip()

        #create gender
        gender = ''

        if mapping["gender"]:
            value = row.get(mapping['gender'])
            if pd.notna(value):
                gender = str(value).strip()

        # create alternative phone

        alternative_phone = ''
        if mapping["alternative_phone"]:
            value = row.get(mapping["alternative_phone"])
            if pd.notna(value):
                alternative_phone = str(value).strip()

        #CREATE  OR  UPDATE

        student, created = Student.objects.update_or_create(
            admission_num = admission_num,

            defaults = {
                "admission_num":admission_num,
                "name":name,
                "age":age,
                "date_of_birth":date_of_birth,
                "admission_date":admission_date,
                "parent_phone":parent_phone,
                "stream":stream,
                "student_class":student_class,
                "gender":gender,
                "parent_relationship":parent_relationship,
                "medical_notes":medical_notes,
                "special_needs":special_needs,
                "home_area":home_area,
                "alternative_phone":alternative_phone,

            }
        )

        if created:
            created_count += 1
        else:
            updated_count += 1

    request.session.pop("student_import_data",None)
    request.session.pop("student_import_columns",None)
    request.session.pop("student_import_mapping",None)
    request.session.pop("student_import_preview",None)

    messages.success(request, "IMPORT COMPLETED:"
                              f"{created_count} students created,"
                              f"{updated_count} students updated,"
                              f"{skipped_count} students skipped.")

    return redirect("students:student_list")
                              




    

    
    

        



        




    
             
         




        

        

        
    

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
