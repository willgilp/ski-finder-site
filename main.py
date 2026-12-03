from drafter import *
from dataclasses import dataclass
from typing import Any


set_site_information(
    author="CS1 Student",
    description="Ski Finder helps skiers find skis based on their skill level, "
                "preferred terrain, and budget.",
    sources="",
    planning="",
    links=["https://github.com/willgilp/ski-finder-site"]
)


# This class stores information about one type of ski.
@dataclass
class Ski:
    name: str
    terrain: str
    skill_level: str
    price: int
    description: str
    is_favorite: bool


# This class stores all the information the website needs.
@dataclass
class State:
    skill_level: str
    preferred_terrain: str
    height: str
    weight: str
    budget: str
    ski_options: list[Ski]
    recommended_skis: list[Ski]
    favorite_skis: list[Ski]
    message: str
    viewing_ski: str


def get_budget_limit(budget: str) -> int:
    """
    This function determines the maximum price based on the
    budget selected by the user in the questionnaire.
    """
    if budget == "Under $300":
        return 299
    elif budget == "$300-$500":
        return 500
    elif budget == "$500-$800":
        return 800
    else:
        return 10000


def get_ski_length_suggestion(height: str, skill_level: str) -> str:
    """
    This function estimates a starting ski length based on
    the user's height and skill level.

    Beginners generally start with shorter skis, while
    advanced skiers may prefer longer skis.
    This is a simplified estimate, not a professional ski fitting.
    """
    try:
        height_inches = float(height)
    except ValueError:
        return "Enter your height in inches to receive a ski length estimate."

    if height_inches < 54 or height_inches > 76:
        return "Your height is outside this estimate's range. Ask a ski shop for help."

    height_cm = height_inches * 2.54

    if skill_level == "Beginner":
        ski_length = round(height_cm - 13)
    elif skill_level == "Intermediate":
        ski_length = round(height_cm - 3)
    else:
        ski_length = round(height_cm + 7)

    return (
        "Your estimated starting ski length is about "
        + str(ski_length) + " cm."
    )


def get_match_explanation(ski: Ski, state: State) -> str:
    """
    This function explains why a certain ski was recommended
    based on the user's skill level and preferred terrain.
    """
    if (ski.terrain == state.preferred_terrain
            and ski.skill_level == state.skill_level):
        return "This ski matches your preferred terrain and skill level."
    elif ski.terrain == state.preferred_terrain:
        return "This ski matches your preferred terrain."
    elif ski.skill_level == state.skill_level:
        return "This ski matches your skill level."
    else:
        return "This ski is an alternative worth considering."


@route
def index(state: State) -> Page:
    """
    Initial page that you are greeted with.
    Gives you 3 different options of buttons to click from.
    One brings you to the questionnaire page to find skis for you,
    another brings you to your favorites, and the last button brings
    you to the information about the website.
    """
    state.viewing_ski = ""

    page = Page(state, [
        Header("Welcome to Ski Finder!"),
        "Find skis that fit your experience, preferred terrain, and budget.",
        "Not sure what certain ski terms mean? Ski Finder helps with that.",
        "",
        Button("Find My Skis", "questionnaire_page"),
        Button("View My Favorites", "favorites_page"),
        Button("About Ski Finder", "about_page")
    ])

    return page


@route
def questionnaire_page(state: State) -> Page:
    """
    Questionnaire page that helps you find skis recommended
    for your preferences.
    """
    page = Page(state, [
        Header("Ski Finder Questionnaire"),
        "Choose the answers that best describe you.",
        "",
        "What is your skiing skill level?",
        SelectBox("skill_level", [
            "Beginner", "Intermediate", "Advanced"
        ], state.skill_level),
        "",
        "What type of terrain do you prefer?",
        SelectBox("preferred_terrain", [
            "Groomed runs", "All-mountain", "Powder"
        ], state.preferred_terrain),
        "",
        "What is your height in inches?",
        TextBox("height", state.height),
        "",
        "What is your weight in pounds?",
        TextBox("weight", state.weight),
        "",
        "What is your budget?",
        SelectBox("budget", [
            "Under $300", "$300-$500", "$500-$800", "$800+"
        ], state.budget),
        "",
        Button("Find My Recommendations", "submit_preferences"),
        Button("Reset My Answers", "reset_questionnaire"),
        Button("Back to Home", "index")
    ])

    return page


@route
def submit_preferences(state: State, skill_level: str,
                       preferred_terrain: str, height: str,
                       weight: str, budget: str) -> Page:
    """
    This route receives all the answers from the questionnaire
    and processes the answers.

    It separates the skis into groups based on the user's budget,
    terrain, and skill level. Exact matches are shown first, but
    other options are also displayed so the user always gets results.
    """
    state.skill_level = skill_level
    state.preferred_terrain = preferred_terrain
    state.height = height
    state.weight = weight
    state.budget = budget
    state.viewing_ski = ""

    state.recommended_skis = []

    budget_limit = get_budget_limit(state.budget)

    # Create lists to organize the skis by how well they match.
    affordable_exact = []
    affordable_terrain = []
    affordable_skill = []
    affordable_other = []

    over_budget_exact = []
    over_budget_terrain = []
    over_budget_skill = []
    over_budget_other = []

    # Go through every ski and place it in the appropriate list.
    for ski in state.ski_options:

        exact_match = (
            ski.terrain == state.preferred_terrain
            and ski.skill_level == state.skill_level
        )

        terrain_match = ski.terrain == state.preferred_terrain
        skill_match = ski.skill_level == state.skill_level

        if ski.price <= budget_limit:

            if exact_match:
                affordable_exact.append(ski)
            elif terrain_match:
                affordable_terrain.append(ski)
            elif skill_match:
                affordable_skill.append(ski)
            else:
                affordable_other.append(ski)

        else:

            if exact_match:
                over_budget_exact.append(ski)
            elif terrain_match:
                over_budget_terrain.append(ski)
            elif skill_match:
                over_budget_skill.append(ski)
            else:
                over_budget_other.append(ski)

    # Put the different groups together in order of importance.
    # Affordable options come before options over the budget.
    ranked_skis = []

    ranked_skis.extend(affordable_exact)
    ranked_skis.extend(affordable_terrain)
    ranked_skis.extend(affordable_skill)
    ranked_skis.extend(affordable_other)

    ranked_skis.extend(over_budget_exact)
    ranked_skis.extend(over_budget_terrain)
    ranked_skis.extend(over_budget_skill)
    ranked_skis.extend(over_budget_other)

    # Display up to three recommendations.
    for ski in ranked_skis:
        if len(state.recommended_skis) < 3:
            state.recommended_skis.append(ski)

    # Count how many recommendations are within the budget
    # and how many are exact matches.
    affordable_count = 0
    exact_match_count = 0

    for ski in state.recommended_skis:
        if ski.price <= budget_limit:
            affordable_count += 1

        if (ski.terrain == state.preferred_terrain
                and ski.skill_level == state.skill_level
                and ski.price <= budget_limit):
            exact_match_count += 1

    # Give the user a message explaining the results.
    if affordable_count == 0:
        state.message = (
            "None of the sample skis are within your selected budget. "
            "We are showing the closest available options, but their "
            "prices are over your budget."
        )
    elif exact_match_count == 0:
        state.message = (
            "No exact matches were found. We are showing the closest "
            "available options based on your answers."
        )
    else:
        state.message = (
            "We found skis that match your preferences! "
            "Other options are included for comparison."
        )

    return results_page(state)


@route
def results_page(state: State) -> Page:
    """
    Page that displays the results.
    The recommended skis are displayed with their descriptions,
    prices, and explanations of why they were selected.
    """
    state.viewing_ski = ""

    budget_limit = get_budget_limit(state.budget)

    content: list[Any] = [
        Header("Your Ski Recommendations"),
        state.message,
        "",
        "Your preferences:",
        "Skill level: " + state.skill_level,
        "Preferred terrain: " + state.preferred_terrain,
        "Budget: " + state.budget,
        ""
    ]

    if state.height != "":
        content.append("Height: " + state.height + " inches")
    else:
        content.append("Height: Not provided")

    if state.weight != "":
        content.append("Weight: " + state.weight + " pounds")
    else:
        content.append("Weight: Not provided")

    # Display the estimated ski length using the user's height.
    content.append("")
    content.append("Your Ski Length Estimate:")
    content.append(
        get_ski_length_suggestion(state.height, state.skill_level)
    )
    content.append("")

    content.append(
        "This is only a starting estimate. Your weight, terrain, "
        "ski model, and skiing style can also affect the correct length."
    )
    content.append("")

    # Display every ski in the recommendation list.
    if len(state.recommended_skis) == 0:
        content.append("There are no ski options available yet.")
    else:
        for ski in state.recommended_skis:
            content.append(Header(ski.name))
            content.append("Terrain: " + ski.terrain)
            content.append("Skill level: " + ski.skill_level)
            content.append("Sample price: $" + str(ski.price))
            content.append(ski.description)
            content.append(get_match_explanation(ski, state))

            if ski.price <= budget_limit:
                content.append("This ski is within your selected budget.")
            else:
                content.append("This ski is over your selected budget.")

            if ski.is_favorite:
                favorite_label = "Remove from Favorites"
            else:
                favorite_label = "Add to Favorites"

            content.append(
                Button(
                    "View Details",
                    "ski_details_page",
                    {"ski_name": ski.name}
                )
            )

            content.append(
                Button(
                    favorite_label,
                    "toggle_favorite",
                    {"ski_name": ski.name}
                )
            )

            content.append("")

    content.append(Button("Change My Answers", "questionnaire_page"))
    content.append(Button("View Favorites", "favorites_page"))
    content.append(Button("Back to Home", "index"))

    page = Page(state, content)

    return page


@route
def ski_details_page(state: State, ski_name: str) -> Page:
    """
    This page explains more in-depth details about the skis
    found for the user.
    """
    state.viewing_ski = ski_name

    content: list[Any] = [Header("Ski Details")]
    ski_found = False

    # Search the ski list for the selected ski.
    for ski in state.ski_options:
        if ski.name == ski_name:
            ski_found = True

            content.append(Header(ski.name))
            content.append("Terrain: " + ski.terrain)
            content.append("Skill level: " + ski.skill_level)
            content.append("Sample price: $" + str(ski.price))
            content.append("Description: " + ski.description)
            content.append(get_match_explanation(ski, state))

            # Display the user's estimated ski length.
            content.append("")
            content.append("Your Ski Length Estimate:")
            content.append(
                get_ski_length_suggestion(state.height, state.skill_level)
            )

            if ski.is_favorite:
                content.append("This ski is in your favorites.")
                favorite_label = "Remove from Favorites"
            else:
                content.append("This ski is not in your favorites.")
                favorite_label = "Add to Favorites"

            content.append(
                "For an appropriate ski length, compare your height "
                "and weight with the manufacturer's sizing chart or "
                "ask a ski shop for help."
            )

            content.append(
                Button(
                    favorite_label,
                    "toggle_favorite",
                    {"ski_name": ski.name}
                )
            )

    if not ski_found:
        content.append("Sorry, that ski could not be found.")

    content.append(Button("Back to Recommendations", "results_page"))
    content.append(Button("Back to Home", "index"))

    page = Page(state, content)

    return page


@route
def toggle_favorite(state: State, ski_name: str) -> Page:
    """
    This route adds a ski to favorites or removes it.

    If the ski is already a favorite, it will be removed.
    If it is not a favorite, it will be added.
    """
    ski_found = False
    was_viewing_details = state.viewing_ski == ski_name

    for ski in state.ski_options:
        if ski.name == ski_name:
            ski_found = True

            if ski.is_favorite == False:
                ski.is_favorite = True

                # Add the ski only if it is not already in favorites.
                favorite_found = False

                for favorite in state.favorite_skis:
                    if favorite.name == ski_name:
                        favorite_found = True

                if favorite_found == False:
                    state.favorite_skis.append(ski)

                state.message = ski.name + " was added to favorites."

            else:
                ski.is_favorite = False

                # Make a new list without the selected ski.
                remaining_favorites = []

                for favorite in state.favorite_skis:
                    if favorite.name != ski_name:
                        remaining_favorites.append(favorite)

                state.favorite_skis = remaining_favorites
                state.message = ski.name + " was removed from favorites."

    if not ski_found:
        state.message = "Sorry, that ski could not be found."

    # Return to the page where the user changed the favorite.
    if was_viewing_details:
        return ski_details_page(state, ski_name)
    else:
        return results_page(state)


@route
def favorites_page(state: State) -> Page:
    """
    Page that displays the person's favorites.
    You will see all of the skis that you selected as favorites
    on this page.
    """
    state.viewing_ski = ""

    content: list[Any] = [
        Header("My Favorite Skis"),
        state.message,
        ""
    ]

    if len(state.favorite_skis) == 0:
        content.append("You have not added any skis to your favorites yet.")
    else:
        # Display each ski in the favorites list.
        for ski in state.favorite_skis:
            content.append(Header(ski.name))
            content.append("Terrain: " + ski.terrain)
            content.append("Skill level: " + ski.skill_level)
            content.append("Sample price: $" + str(ski.price))
            content.append(ski.description)

            content.append(
                Button(
                    "View Details",
                    "ski_details_page",
                    {"ski_name": ski.name}
                )
            )

            content.append(
                Button(
                    "Remove from Favorites",
                    "remove_favorite",
                    {"ski_name": ski.name}
                )
            )

            content.append("")

    content.append(Button("Back to Recommendations", "results_page"))
    content.append(Button("Back to Home", "index"))

    page = Page(state, content)

    return page


@route
def about_page(state: State) -> Page:
    """
    The about page that you can click on in the home page.
    This page serves as a way to explain the purpose of this website,
    and any limitations experienced too.
    """
    page = Page(state, [
        Header("About Ski Finder"),
        "Ski Finder is designed to help beginners and other skiers "
        "understand what types of skis might fit their needs.",
        "",
        "The recommendations are based on skill level, preferred terrain, "
        "and budget.",
        "",
        "The prices are sample prices for this project. They are not "
        "live prices from ski stores.",
        "",
        "If there is no exact match, Ski Finder shows alternative options "
        "instead of leaving the results page empty.",
        "",
        "Height is used to estimate a starting ski length based on "
        "your skill level. This estimate is not a professional fitting.",
        "",
        "Weight can also affect ski sizing, but this version does not "
        "calculate an exact length using weight.",
        "",
        "Always check a manufacturer's sizing chart or ask a ski shop "
        "before purchasing skis.",
        "",
        Button("Back to Home", "index")
    ])

    return page


@route
def remove_favorite(state: State, ski_name: str) -> Page:
    """
    This function removes a ski that you favorited.
    You may not like the ski that you picked anymore and want to
    remove it, so this function helps with that.
    """
    remaining_favorites = []
    ski_found = False

    for favorite in state.favorite_skis:
        if favorite.name != ski_name:
            remaining_favorites.append(favorite)
        else:
            ski_found = True

    state.favorite_skis = remaining_favorites

    for ski in state.ski_options:
        if ski.name == ski_name:
            ski.is_favorite = False

    if ski_found:
        state.message = ski_name + " was removed from favorites."
    else:
        state.message = "That ski was not in your favorites."

    return favorites_page(state)


@route
def reset_questionnaire(state: State) -> Page:
    """
    This route clears the questionnaire
    and recommendation information.
    """
    state.skill_level = "Beginner"
    state.preferred_terrain = "Groomed runs"
    state.height = ""
    state.weight = ""
    state.budget = "$300-$500"
    state.recommended_skis = []
    state.message = "Your answers have been reset."
    state.viewing_ski = ""

    return questionnaire_page(state)


# Create the sample skis and the starting State.
starting_state = State(
    "Beginner",
    "Groomed runs",
    "",
    "",
    "$300-$500",
    [
        Ski(
            "Rossignol Experience 76",
            "Groomed runs",
            "Beginner",
            350,
            "A forgiving ski designed to help newer skiers learn "
            "and make turns on groomed trails.",
            False
        ),
        Ski(
            "Atomic Redster Q4",
            "Groomed runs",
            "Intermediate",
            450,
            "A frontside ski for skiers who enjoy making turns "
            "on prepared trails.",
            False
        ),
        Ski(
            "Salomon Stance 84",
            "All-mountain",
            "Intermediate",
            650,
            "An all-mountain ski for exploring different conditions "
            "around the resort.",
            False
        ),
        Ski(
            "Nordica Enforcer 94",
            "All-mountain",
            "Advanced",
            800,
            "A stronger all-mountain ski for experienced skiers "
            "who want stability at higher speeds.",
            False
        ),
        Ski(
            "K2 Mindbender 99Ti",
            "Powder",
            "Advanced",
            850,
            "A wider ski for experienced skiers who enjoy softer "
            "snow and off-trail conditions.",
            False
        ),
        Ski(
            "Salomon QST 92",
            "All-mountain",
            "Beginner",
            480,
            "A versatile ski that can help newer skiers explore "
            "more than just groomed trails.",
            False
        ),
        Ski(
            "Salomon QST 98",
            "Powder",
            "Intermediate",
            700,
            "A versatile wider ski for intermediate skiers who "
            "want to explore softer snow and off-trail conditions.",
            False
        ),
        Ski(
            "K2 Mindbender 85",
            "Groomed runs",
            "Intermediate",
            550,
            "An all-around frontside option for intermediate skiers "
            "who enjoy skiing on groomed trails.",
            False
        ),
        Ski(
            "Atomic Bent 90",
            "All-mountain",
            "Intermediate",
            600,
            "A versatile ski for intermediate skiers who want to "
            "explore different parts of the mountain.",
            False
        )
    ],
    [],
    [],
    "",
    ""
)


# Make a fresh State for each test.
def make_test_state() -> State:
    test_ski_options = []

    for ski in starting_state.ski_options:
        test_ski_options.append(
            Ski(
                ski.name,
                ski.terrain,
                ski.skill_level,
                ski.price,
                ski.description,
                False
            )
        )

    return State(
        "Beginner",
        "Groomed runs",
        "",
        "",
        "$300-$500",
        test_ski_options,
        [],
        [],
        "",
        ""
    )


# TESTS

# Test home page.
test_state = make_test_state()
assert_equal(index(test_state).content[0], Header("Welcome to Ski Finder!"))

# Test questionnaire page.
test_state = make_test_state()
assert_equal(
    questionnaire_page(test_state).content[0],
    Header("Ski Finder Questionnaire")
)

# Test beginner recommendations.
test_state = make_test_state()
submit_preferences(
    test_state,
    "Beginner",
    "Groomed runs",
    "66",
    "150",
    "$300-$500"
)
assert_equal(test_state.skill_level, "Beginner")
assert_equal(test_state.preferred_terrain, "Groomed runs")
assert_equal(test_state.height, "66")
assert_equal(test_state.weight, "150")
assert_equal(len(test_state.recommended_skis), 3)
assert_equal(
    test_state.recommended_skis[0].name,
    "Rossignol Experience 76"
)

# Test powder recommendations.
test_state = make_test_state()
submit_preferences(
    test_state,
    "Intermediate",
    "Powder",
    "66",
    "150",
    "$500-$800"
)
assert_equal(len(test_state.recommended_skis), 3)
assert_equal(test_state.recommended_skis[0].name, "Salomon QST 98")

# Test that a user still receives recommendations with no exact match.
test_state = make_test_state()
submit_preferences(
    test_state,
    "Beginner",
    "Powder",
    "66",
    "150",
    "$300-$500"
)
assert_equal(len(test_state.recommended_skis), 3)
assert_equal(
    test_state.message,
    "No exact matches were found. We are showing the closest "
    "available options based on your answers."
)

# Test that the budget affects the recommendations.
test_state = make_test_state()
submit_preferences(
    test_state,
    "Beginner",
    "Groomed runs",
    "66",
    "150",
    "Under $300"
)
assert_equal(
    test_state.message,
    "None of the sample skis are within your selected budget. "
    "We are showing the closest available options, but their "
    "prices are over your budget."
)

# Test the ski length estimate.
assert_equal(
    get_ski_length_suggestion("68", "Beginner"),
    "Your estimated starting ski length is about 160 cm."
)
assert_equal(
    get_ski_length_suggestion("68", "Intermediate"),
    "Your estimated starting ski length is about 170 cm."
)
assert_equal(
    get_ski_length_suggestion("68", "Advanced"),
    "Your estimated starting ski length is about 180 cm."
)
assert_equal(
    get_ski_length_suggestion("", "Beginner"),
    "Enter your height in inches to receive a ski length estimate."
)

# Test results page.
test_state = make_test_state()
test_state.recommended_skis.append(test_state.ski_options[0])
assert_equal(
    results_page(test_state).content[0],
    Header("Your Ski Recommendations")
)

# Test ski details page.
test_state = make_test_state()
ski_details_page(test_state, "Rossignol Experience 76")
assert_equal(test_state.viewing_ski, "Rossignol Experience 76")

# Test adding a favorite.
test_state = make_test_state()
toggle_favorite(test_state, "Rossignol Experience 76")
assert_equal(test_state.ski_options[0].is_favorite, True)
assert_equal(len(test_state.favorite_skis), 1)
assert_equal(
    test_state.favorite_skis[0].name,
    "Rossignol Experience 76"
)

# Test removing a favorite by toggling it again.
test_state = make_test_state()
toggle_favorite(test_state, "Rossignol Experience 76")
toggle_favorite(test_state, "Rossignol Experience 76")
assert_equal(test_state.ski_options[0].is_favorite, False)
assert_equal(len(test_state.favorite_skis), 0)

# Test that the favorites page displays correctly.
test_state = make_test_state()
test_state.favorite_skis.append(test_state.ski_options[0])
test_state.ski_options[0].is_favorite = True
assert_equal(
    favorites_page(test_state).content[0],
    Header("My Favorite Skis")
)

# Test removing a favorite from the favorites page.
test_state = make_test_state()
test_state.favorite_skis.append(test_state.ski_options[0])
test_state.ski_options[0].is_favorite = True
remove_favorite(test_state, "Rossignol Experience 76")
assert_equal(len(test_state.favorite_skis), 0)
assert_equal(test_state.ski_options[0].is_favorite, False)

# Test about page.
test_state = make_test_state()
assert_equal(
    about_page(test_state).content[0],
    Header("About Ski Finder")
)

# Test resetting questionnaire.
test_state = make_test_state()
test_state.skill_level = "Advanced"
test_state.preferred_terrain = "Powder"
test_state.height = "70"
test_state.weight = "180"
test_state.budget = "$800+"
test_state.recommended_skis.append(test_state.ski_options[0])

reset_questionnaire(test_state)

assert_equal(test_state.skill_level, "Beginner")
assert_equal(test_state.preferred_terrain, "Groomed runs")
assert_equal(test_state.height, "")
assert_equal(test_state.weight, "")
assert_equal(test_state.budget, "$300-$500")
assert_equal(len(test_state.recommended_skis), 0)
assert_equal(test_state.viewing_ski, "")


# Start the website.
start_server(starting_state)



