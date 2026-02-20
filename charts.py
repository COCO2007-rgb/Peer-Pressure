import matplotlib.pyplot as plt
from db import get_all_results

def generate_age_group_pie():
    data = get_all_results()
    counts = {}

    for row in data:
        group = row['group_name']
        counts[group] = counts.get(group, 0) + 1

    if not counts:
        return None

    plt.figure()
    plt.pie(counts.values(), labels=counts.keys(), autopct='%1.1f%%')
    plt.title("Age Group Distribution")
    path = "static/pie.png"
    plt.savefig(path)
    plt.close()
    return path