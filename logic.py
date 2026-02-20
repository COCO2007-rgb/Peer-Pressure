from db import save_result

def process_and_save(age, group, form):
    score = 0
    for v in form.values():
        try:
            score += int(v)
        except:
            pass

    if score < 10:
        level = "Low"
    elif score < 20:
        level = "Medium"
    else:
        level = "High"

    save_result(group, score,level)
    return score, level