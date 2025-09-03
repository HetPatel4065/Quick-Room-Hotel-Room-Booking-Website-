from django.shortcuts import render ,redirect
from django.http import HttpResponse , HttpResponseRedirect
from django.http import JsonResponse
from .models import Hotels,Rooms,Reservation
from django.contrib import messages
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
import datetime
# Create your views here.

#homepage
def homepage(request):
    all_location = Hotels.objects.values_list('location','id').distinct().order_by()
    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)
    max_date = today + datetime.timedelta(days=180)
    if request.method == "POST":
        try:
            hotel = Hotels.objects.all().get(id=int(request.POST['search_location']))
            capacity_required = int(request.POST['capacity'])
            check_in = datetime.datetime.strptime(request.POST['cin'], "%Y-%m-%d").date()
            check_out = datetime.datetime.strptime(request.POST['cout'], "%Y-%m-%d").date()
            room_type = request.POST.get('room_type') or ''
            max_price = request.POST.get('max_price')
            sort_by = request.POST.get('sort_by') or 'price_asc'

            # Find rooms in this hotel with enough capacity and not overlapping with any reservation
            conflicting_reservations = Reservation.objects.filter(
                room__hotel=hotel
            ).filter(
                # overlap condition: not (existing.check_out <= new.check_in or existing.check_in >= new.check_out)
                check_out__gt=check_in,
                check_in__lt=check_out
            )
            conflicted_room_ids = conflicting_reservations.values_list('room_id', flat=True)

            room_qs = Rooms.objects.filter(
                hotel=hotel,
                capacity__gte=capacity_required
            ).exclude(id__in=conflicted_room_ids)

            if room_type:
                room_qs = room_qs.filter(room_type=room_type)
            if max_price:
                try:
                    room_qs = room_qs.filter(price__lte=int(max_price))
                except:
                    pass

            if sort_by == 'price_desc':
                room_qs = room_qs.order_by('-price')
            elif sort_by == 'capacity_desc':
                room_qs = room_qs.order_by('-capacity')
            else:
                room_qs = room_qs.order_by('price')

            room = list(room_qs)

            if len(room) == 0:
                messages.warning(request, "Sorry No Rooms Are Available on this time period")
            data = {
                'rooms': room,
                'all_location': all_location,
                'flag': True,
                'todays_date': today.strftime('%Y-%m-%d'),
                'tommorow': tomorrow.strftime('%Y-%m-%d'),
                'max_date': max_date.strftime('%Y-%m-%d')
            }
            response = render(request, 'index.html', data)
        except Exception as e:
            messages.error(request, e)
            response = render(request, 'index.html', {
                'all_location': all_location,
                'todays_date': today.strftime('%Y-%m-%d'),
                'tommorow': tomorrow.strftime('%Y-%m-%d'),
                'max_date': max_date.strftime('%Y-%m-%d')
            })
    else:
        data = {
            'all_location': all_location,
            'todays_date': today.strftime('%Y-%m-%d'),
            'tommorow': tomorrow.strftime('%Y-%m-%d'),
            'max_date': max_date.strftime('%Y-%m-%d')
        }
        response = render(request, 'index.html', data)
    return HttpResponse(response)

#about
def aboutpage(request):
    return HttpResponse(render(request,'about.html'))

#contact page
def contactpage(request):
    return HttpResponse(render(request,'contact.html'))

#user sign up
def user_sign_up(request):
    if request.method =="POST":
        user_name = request.POST['username']
        
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.warning(request,"Password didn't matched")
            return redirect('userloginpage')
        
        try:
            if User.objects.all().get(username=user_name):
                messages.warning(request,"Username Not Available")
                return redirect('userloginpage')
        except:
            pass
            

        new_user = User.objects.create_user(username=user_name,password=password1)
        new_user.is_superuser=False
        new_user.is_staff=False
        new_user.save()
        messages.success(request,"Registration Successfull")
        return redirect("userloginpage")
    return HttpResponse('Access Denied')
#staff sign up
def staff_sign_up(request):
    if request.method =="POST":
        user_name = request.POST['username']
        
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.success(request,"Password didn't Matched")
            return redirect('staffloginpage')
        try:
            if User.objects.all().get(username=user_name):
                messages.warning(request,"Username Already Exist")
                return redirect("staffloginpage")
        except:
            pass
        
        new_user = User.objects.create_user(username=user_name,password=password1)
        new_user.is_superuser=False
        new_user.is_staff=True
        new_user.save()
        messages.success(request," Staff Registration Successfull")
        return redirect("staffloginpage")
    else:

        return HttpResponse('Access Denied')
#user login and signup page
def user_log_sign_page(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['pswd']

        user = authenticate(username=email,password=password)
        try:
            if user.is_staff:
                
                messages.error(request,"Incorrect username or Password")
                return redirect('staffloginpage')
        except:
            pass
        
        if user is not None:
            login(request,user)
            messages.success(request,"successful logged in")
            print("Login successfull")
            return redirect('homepage')
        else:
            messages.warning(request,"Incorrect username or password")
            return redirect('userloginpage')

    response = render(request,'user/userlogsign.html')
    return HttpResponse(response)

#logout for admin and user 
def logoutuser(request):
    if request.method =='GET':
        logout(request)
        messages.success(request,"Logged out successfully")
        print("Logged out successfully")
        return redirect('homepage')
    else:
        print("logout unsuccessfull")
        return redirect('userloginpage')

#staff login and signup page
def staff_log_sign_page(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(username=username,password=password)
        
        if user.is_staff:
            login(request,user)
            return redirect('staffpanel')
        
        else:
            messages.success(request,"Incorrect username or password")
            return redirect('staffloginpage')
    response = render(request,'staff/stafflogsign.html')
    return HttpResponse(response)

#staff panel page
@login_required(login_url='/staff')
def panel(request):
    
    if request.user.is_staff == False:
        return HttpResponse('Access Denied')
    
    rooms = Rooms.objects.all()
    total_rooms = len(rooms)
    reserved = Reservation.objects.count()
    available_rooms = max(total_rooms - reserved, 0)
    unavailable_rooms = max(total_rooms - available_rooms, 0)

    hotel = Hotels.objects.values_list('location','id').distinct().order_by()

    response = render(request,'staff/panel.html',{'location':hotel,'reserved':reserved,'rooms':rooms,'total_rooms':total_rooms,'available':available_rooms,'unavailable':unavailable_rooms})
    return HttpResponse(response)

@login_required(login_url='/staff')
def room_stats_api(request):
    if request.user.is_staff == False:
        return JsonResponse({'error': 'Access Denied'}, status=403)
    rooms = Rooms.objects.all().values('id','status')
    total_rooms = Rooms.objects.count()
    reserved = Reservation.objects.count()
    available_rooms = max(total_rooms - reserved, 0)
    unavailable_rooms = max(total_rooms - available_rooms, 0)
    return JsonResponse({
        'totals': {
            'total': total_rooms,
            'unavailable': unavailable_rooms,
            'reserved': reserved,
            'available': available_rooms
        },
        'rooms': list(rooms),
    })

#for editing room information
@login_required(login_url='/staff')
def edit_room(request):
    if request.user.is_staff == False:   
        return HttpResponse('Access Denied')
    if request.method == 'POST' and request.user.is_staff:
        print(request.POST)
        old_room = Rooms.objects.all().get(id= int(request.POST['roomid']))
        hotel = Hotels.objects.all().get(id=int(request.POST['hotel']))
        old_room.room_type  = request.POST['roomtype']
        old_room.capacity   =int(request.POST['capacity'])
        old_room.price      = int(request.POST['price'])
        old_room.size       = int(request.POST['size'])
        old_room.hotel      = hotel
        old_room.status     = request.POST['status']
        old_room.roomnumber = int(request.POST['roomnumber'])

        old_room.save()
        messages.success(request,"Room Details Updated Successfully")
        return redirect('staffpanel')
    else:
    
        room_id = request.GET['roomid']
        room = Rooms.objects.all().get(id=room_id)
        response = render(request,'staff/editroom.html',{'room':room})
        return HttpResponse(response)

#for adding room
@login_required(login_url='/staff')
def add_new_room(request):
    if request.user.is_staff == False:
        return HttpResponse('Access Denied')
    if request.method == "POST":
        total_rooms = len(Rooms.objects.all())
        new_room = Rooms()
        hotel = Hotels.objects.all().get(id = int(request.POST['hotel']))
        print(f"id={hotel.id}")
        print(f"name={hotel.name}")


        new_room.roomnumber = total_rooms + 1
        new_room.room_type  = request.POST['roomtype']
        new_room.capacity   = int(request.POST['capacity'])
        new_room.size       = int(request.POST['size'])
        new_room.hotel      = hotel
        new_room.status     = request.POST['status']
        new_room.price      = int(request.POST['price'])

        new_room.save()
        messages.success(request,"New Room Added Successfully")
    
    return redirect('staffpanel')

#booking room page
@login_required(login_url='/user')
def book_room_page(request):
    room = Rooms.objects.all().get(id=int(request.GET['roomid']))
    return HttpResponse(render(request,'user/bookroom.html',{'room':room}))

#For booking the room
@login_required(login_url='/user')
def book_room(request):
    
    if request.method =="POST":

        room_id = int(request.POST['room_id'])
        room = Rooms.objects.get(id=room_id)

        check_in = datetime.datetime.strptime(request.POST['check_in'], "%Y-%m-%d").date()
        check_out = datetime.datetime.strptime(request.POST['check_out'], "%Y-%m-%d").date()

        # Check overlapping reservations for this room
        conflict_exists = Reservation.objects.filter(
            room=room,
            check_out__gt=check_in,
            check_in__lt=check_out
        ).exists()
        if conflict_exists:
            messages.warning(request, "Sorry This Room is unavailable for Booking")
            return redirect("homepage")

        booking_id = f"{room_id}-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"

        reservation = Reservation()
        reservation.guest = request.user
        reservation.room = room
        reservation.check_in = check_in
        reservation.check_out = check_out
        reservation.booking_id = booking_id
        reservation.save()

        # Mark room as not available
        room.status = '2'
        room.save(update_fields=['status'])

        messages.success(request, "Congratulations! Booking Successfull")

        return redirect("homepage")
    else:
        return HttpResponse('Access Denied')

def handler404(request, exception, template_name='404.html'):
    return render(request, template_name, status=404)

@login_required(login_url='/staff')   
def view_room(request):
    room_id = request.GET['roomid']
    room = Rooms.objects.all().get(id=room_id)

    reservation = Reservation.objects.all().filter(room=room)
    return HttpResponse(render(request,'staff/viewroom.html',{'room':room,'reservations':reservation}))

@login_required(login_url='/user')
def user_bookings(request):
    if request.user.is_authenticated == False:
        return redirect('userloginpage')
    user = User.objects.all().get(id=request.user.id)
    print(f"request user id ={request.user.id}")
    bookings = Reservation.objects.all().filter(guest=user)
    if not bookings:
        messages.warning(request,"No Bookings Found")
    return HttpResponse(render(request,'user/mybookings.html',{'bookings':bookings}))

@login_required(login_url='/staff')
def add_new_location(request):
    if request.method == "POST" and request.user.is_staff:
        owner = request.POST['new_owner']
        location = request.POST['new_city']
        state = request.POST['new_state']
        country = request.POST['new_country']
        
        hotels = Hotels.objects.all().filter(location = location , state = state)
        if hotels:
            messages.warning(request,"Sorry City at this Location already exist")
            return redirect("staffpanel")
        else:
            new_hotel = Hotels()
            new_hotel.owner = owner
            new_hotel.location = location
            new_hotel.state = state
            new_hotel.country = country
            new_hotel.save()
            messages.success(request,"New Location Has been Added Successfully")
            return redirect("staffpanel")

    else:
        return HttpResponse("Not Allowed")
    
#for showing all bookings to staff
@login_required(login_url='/staff')
def all_bookings(request):
   
    bookings = Reservation.objects.all()
    if not bookings:
        messages.warning(request,"No Bookings Found")
    return HttpResponse(render(request,'staff/allbookings.html',{'bookings':bookings})) 