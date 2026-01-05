from datetime import datetime, timedelta

TRIAL_DAYS = 7

def start_trial(user):
    user['trial_start'] = datetime.now()
    user['trial_end'] = datetime.now() + timedelta(days=TRIAL_DAYS)
    user['is_paid'] = False
    return user

def trial_active(user):
    if user.get('is_paid'):
        return True
    if not user.get('trial_end'):
        return False
    return datetime.now() <= user['trial_end']