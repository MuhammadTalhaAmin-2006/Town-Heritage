# Town Heritage - builds a timed tour that fits the user's hours and opening times
from places_data import PLACES, WALK_SPEED
from tour_optimizer import best_order, walk


# Qasim Imran (BSAI25054)
# Minutes since midnight -> 'HH:MM'
def time_text(minutes):
    h = int(minutes // 60) % 24
    m = int(minutes % 60)
    return str(h).zfill(2) + ":" + str(m).zfill(2)


# Walk the tour in order and give each stop an arrival and leaving time (waits if a place is not open yet)
def make_schedule(order, start_time):
    plan = []
    clock = start_time * 60
    for i in range(len(order)):
        place = order[i]
        walk_min = 0
        if i > 0:
            walk_min = round(walk(order[i - 1], place) / WALK_SPEED)
        clock = clock + walk_min
        if i > 0 and clock < PLACES[place]["open"] * 60:
            clock = PLACES[place]["open"] * 60
        arrive = clock
        stay = PLACES[place]["visit"]
        clock = clock + stay
        plan.append({"place": place, "walk": walk_min, "arrive": arrive, "leave": clock})
    return plan


# List any broken rules: tour too long or a visit outside opening hours
def check_constraints(plan, start_time, hours):
    problems = []
    end_limit = (start_time + hours) * 60
    if plan[-1]["leave"] > end_limit:
        problems.append("Tour ends at " + time_text(plan[-1]["leave"]) + ", after your time limit " + time_text(end_limit))
    for stop in plan:
        p = PLACES[stop["place"]]
        if stop["arrive"] < p["open"] * 60 or stop["leave"] > p["close"] * 60:
            problems.append(stop["place"] + ": visit " + time_text(stop["arrive"]) + "-" + time_text(stop["leave"]) +
                            " is outside opening hours " + str(p["open"]) + ":00-" + str(p["close"]) + ":00")
    return problems


# Remove the least interesting place (lowest score, then longest visit)
def choose_places(places, removed):
    worst = None
    for p in places:
        if worst is None:
            worst = p
        elif PLACES[p]["score"] < PLACES[worst]["score"]:
            worst = p
        elif PLACES[p]["score"] == PLACES[worst]["score"] and PLACES[p]["visit"] > PLACES[worst]["visit"]:
            worst = p
    places.remove(worst)
    removed.append(worst)
    return places


# True if the place is open long enough during the user's time window
def fits_opening(place, start_time, hours):
    p = PLACES[place]
    first = max(p["open"], start_time) * 60
    last = min(p["close"], start_time + hours) * 60
    return first + p["visit"] <= last


# Places (not the start) that would be visited while closed
def outside_hours(plan):
    late = []
    for stop in plan[1:]:
        p = PLACES[stop["place"]]
        if stop["arrive"] < p["open"] * 60 or stop["leave"] > p["close"] * 60:
            late.append(stop["place"])
    return late


# Main planner: drop closed places, drop low-score places until the time fits, then build the timed tour
def run_planner(start, wanted, start_time, hours):
    places = []
    removed = []
    # step 1: drop places that are closed for the whole time the user has
    for p in wanted:
        if p == start:
            continue
        if fits_opening(p, start_time, hours):
            places.append(p)
        else:
            removed.append(p + " (closed in your time)")

    # step 2: drop the least interesting places until the tour fits the time limit, then add back what fits
    short = []
    while not fits_in_time(start, places, start_time, hours) and len(places) > 0:
        places = choose_places(places, short)
    for p in short[::-1]:
        if fits_in_time(start, places + [p], start_time, hours):
            places.append(p)
            short.remove(p)

    # step 3: build the tour; if a place is closed at its visit time, or waiting made the tour too long,
    # drop a place and build it again until both rules are met
    while True:
        order = best_order(start, [start] + places)
        plan = make_schedule(order, start_time)
        late = outside_hours(plan)
        if len(late) > 0:
            for p in late:
                places.remove(p)
                removed.append(p + " (closed at visit time)")
        elif plan[-1]["leave"] > (start_time + hours) * 60 and len(places) > 0:
            places = choose_places(places, short)
        else:
            break

    for p in short:
        removed.append(p + " (not enough time)")
    problems = check_constraints(plan, start_time, hours)
    return plan, problems, removed


# True if the best tour of these places ends before the user's time limit
def fits_in_time(start, places, start_time, hours):
    order = best_order(start, [start] + places)
    plan = make_schedule(order, start_time)
    return plan[-1]["leave"] <= (start_time + hours) * 60
