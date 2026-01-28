from django.shortcuts import render
from .services import get_fixtures
import datetime

def index(request):
    params = {}
    
    # Extract allowed parameters from request.GET
    allowed_params = [
        'id', 'ids', 'league', 'season', 'team', 'live', 'date', 
        'from', 'to', 'next', 'last', 'round', 'status', 'venue', 'timezone'
    ]
    
    filter_active = False
    for param in allowed_params:
        if request.GET.get(param):
            params[param] = request.GET.get(param)
            filter_active = True
            
    # default behavior if no params or if 'next' is used (which is failing on free plan): fetch matches for today
    if not filter_active or 'next' in params:
        # 'next' parameter is not available on the free plan, so we fallback to today's matches
        if 'next' in params:
            del params['next']
        today_str = datetime.date.today().strftime('%Y-%m-%d')
        params['date'] = today_str

    data = get_fixtures(params)
    
    matches = []
    if data and 'response' in data:
        matches = data['response']
    
    # API Free Plan Limitation: Only allows access to Yesterday, Today, Tomorrow
    # So we limit the navigation to these 3 days
    dates_list = []
    base_date = datetime.date.today()
    for i in range(-1, 2): # -1 (Yesterday), 0 (Today), 1 (Tomorrow)
        d = base_date + datetime.timedelta(days=i)
        if i == 0:
            label = "Today"
        elif i == 1:
            label = "Tomorrow"
        elif i == -1:
            label = "Yesterday"
        else:
            label = d.strftime("%a %d")
        
        dates_list.append({
            'date': d.strftime("%Y-%m-%d"),
            'label': label,
            'is_active': params.get('date') == d.strftime("%Y-%m-%d") or (not params.get('date') and i == 0 and not params.get('live'))
        })

    # Pass API errors to context if any, to inform user
    error_message = None
    if data and 'errors' in data and data['errors']:
        # If the error is about the plan, make it user friendly
        if 'plan' in data['errors']:
            error_message = f"API Limit: {data['errors']['plan']}"
        else:
            # Join other errors
            error_message = "API Error: " + ", ".join([f"{k}: {v}" for k, v in data['errors'].items()])

    context = {
        'matches': matches,
        'today': datetime.date.today(),
        'dates_list': dates_list,
        'filter_active': filter_active,
        'error_message': error_message
    }
    return render(request, 'fixtures/index.html', context)
