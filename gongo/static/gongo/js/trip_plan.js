
// Get the trip planning form
var form = document.getElementById("tripForm");

var destinationSelect = document.getElementById("destination");
var accommodationSelect = document.getElementById("accommodation");
var activityOptions = document.getElementById("activityOptions");

// Set the minimum travel date to 3 days from today
var travelDateInput = document.getElementById("dot");

function setMinimumTravelDate() {

    var minimumDate = new Date();

    minimumDate.setHours(0, 0, 0, 0);
    minimumDate.setDate(minimumDate.getDate() + 3);

    var year = minimumDate.getFullYear();
    var month = String(minimumDate.getMonth() + 1).padStart(2, "0");
    var day = String(minimumDate.getDate()).padStart(2, "0");

    var minimumDateString = year + "-" + month + "-" + day;

    travelDateInput.min = minimumDateString;
}

// Apply the date restriction
setMinimumTravelDate();

// Accommodation and activity information for each destination
var destinationInformation = {

    "agra": {
        accommodations: [
            { name: "The Oberoi Amarvilas", type: "Luxury Hotel" },
            { name: "ITC Mughal", type: "Luxury Resort" }
        ],
        activities: [
            "Visit the Taj Mahal",
            "Explore Agra Fort",
            "Visit Mehtab Bagh"
        ]
    },

    "ahmedabad": {
        accommodations: [
            { name: "Taj Skyline Ahmedabad", type: "Luxury Hotel" },
            { name: "ITC Narmada", type: "Luxury Hotel" }
        ],
        activities: [
            "Visit Sabarmati Ashram",
            "Explore Adalaj Stepwell",
            "Take an Ahmedabad heritage walk"
        ]
    },

    "darjeeling": {
        accommodations: [
            { name: "MAYFAIR Hill Resort", type: "Heritage Resort" },
            { name: "Taj Chia Kutir Resort & Spa", type: "Luxury Resort" }
        ],
        activities: [
            "Enjoy a Darjeeling Himalayan Railway toy train ride",
            "Explore tea gardens",
            "Watch the sunrise at Tiger Hill"
        ]
    },

    "delhi": {
        accommodations: [
            { name: "Taj Mahal, New Delhi", type: "Luxury Hotel" },
            { name: "Taj Palace, New Delhi", type: "Luxury Hotel" }
        ],
        activities: [
            "Visit India Gate",
            "Explore the Red Fort",
            "Visit Qutub Minar"
        ]
    },

    "goa": {
        accommodations: [
            { name: "Taj Fort Aguada Resort & Spa", type: "Beach Resort" },
            { name: "ITC Grand Goa", type: "Luxury Resort" }
        ],
        activities: [
            "Enjoy beach activities",
            "Experience water sports",
            "Explore Old Goa churches"
        ]
    },

    "hampi": {
        accommodations: [
            { name: "Evolve Back, Hampi", type: "Luxury Resort" }
        ],
        activities: [
            "Explore Hampi monuments and temples",
            "Enjoy a coracle ride",
            "Explore the Hampi boulder landscapes"
        ]
    },

    "hyderabad": {
        accommodations: [
            { name: "Taj Krishna", type: "Luxury Hotel" },
            { name: "Taj Falaknuma Palace", type: "Heritage Hotel" }
        ],
        activities: [
            "Visit Charminar",
            "Explore Golconda Fort",
            "Visit Ramoji Film City"
        ]
    },

    "jaipur": {
        accommodations: [
            { name: "The Oberoi Rajvilas", type: "Luxury Resort" },
            { name: "Jai Mahal Palace", type: "Heritage Hotel" }
        ],
        activities: [
            "Explore Amber Fort",
            "Visit Hawa Mahal",
            "Explore Jaipur City Palace"
        ]
    },

    "jodhpur": {
        accommodations: [
            { name: "Umaid Bhawan Palace", type: "Heritage Hotel" },
            { name: "Taj Hari Mahal", type: "Luxury Hotel" }
        ],
        activities: [
            "Visit Mehrangarh Fort",
            "Explore Jaswant Thada",
            "Take a Blue City heritage walk"
        ]
    },

    "kevadia": {
        accommodations: [
            { name: "Praveg Tent City Narmada", type: "Tent Resort" },
            { name: "Statue of Unity Tent City 1 by Evoke", type: "Tent Resort" }
        ],
        activities: [
            "Visit the Statue of Unity",
            "Explore the Valley of Flowers",
            "Visit Sardar Sarovar Dam"
        ]
    },

    "kodaikanal": {
        accommodations: [
            { name: "Great Trails Kodaikanal by GRT Hotels", type: "Resort" },
            { name: "The Tamara Kodai", type: "Luxury Resort" }
        ],
        activities: [
            "Enjoy boating at Kodaikanal Lake",
            "Walk along Coaker's Walk",
            "Visit Pillar Rocks"
        ]
    },

    "manali": {
        accommodations: [
            { name: "Baragarh Resort & Spa", type: "Luxury Resort" },
            { name: "Span Resort & Spa", type: "Luxury Resort" }
        ],
        activities: [
            "Explore Solang Valley",
            "Visit Hadimba Temple",
            "Enjoy mountain adventure activities"
        ]
    },

    "matheran": {
        accommodations: [
            { name: "Westend Hotel Matheran", type: "Hotel" },
            { name: "The Byke Retreat", type: "Resort" }
        ],
        activities: [
            "Enjoy the Matheran toy train",
            "Visit Charlotte Lake",
            "Explore scenic viewpoints"
        ]
    },

    "meghalaya": {
        accommodations: [
            { name: "Courtyard by Marriott Shillong", type: "Hotel" },
            { name: "Vivanta Meghalaya, Shillong", type: "Hotel" }
        ],
        activities: [
            "Explore living root bridges",
            "Visit Dawki and the Umngot River",
            "Visit Nohkalikai Falls"
        ]
    },

    "mumbai": {
        accommodations: [
            { name: "The Taj Mahal Palace, Mumbai", type: "Luxury Hotel" },
            { name: "Sofitel Mumbai BKC", type: "Luxury Hotel" }
        ],
        activities: [
            "Visit the Gateway of India",
            "Enjoy Marine Drive",
            "Explore Elephanta Caves"
        ]
    },

    "munnar": {
        accommodations: [
            { name: "Kadalaar Bungalow", type: "Heritage Bungalow" },
            { name: "Eden Woods Resorts & Spa", type: "Resort" }
        ],
        activities: [
            "Explore tea plantations",
            "Visit Eravikulam National Park",
            "Explore Mattupetty Dam"
        ]
    },

    "mysore": {
        accommodations: [
            { name: "Radisson Blu Plaza Hotel, Mysore", type: "Luxury Hotel" },
            { name: "The Windflower Resorts and Spa", type: "Resort" }
        ],
        activities: [
            "Visit Mysore Palace",
            "Explore Chamundi Hills",
            "Visit Brindavan Gardens"
        ]
    },

    "rann-of-kutch": {
        accommodations: [
            { name: "White Rann Resort", type: "Desert Resort" },
            { name: "Rann Utsav - The Tent City", type: "Tent Accommodation" }
        ],
        activities: [
            "Experience the White Rann sunset",
            "Enjoy Rann Utsav cultural programmes",
            "Visit Kala Dungar"
        ]
    },

    "shimla": {
        accommodations: [
            { name: "Welcomhotel by ITC Hotels, Shimla", type: "Hotel" },
            { name: "Snow Valley Resorts Shimla", type: "Resort" }
        ],
        activities: [
            "Explore Mall Road",
            "Visit Jakhu Temple",
            "Enjoy sightseeing at Kufri"
        ]
    },

    "udaipur": {
        accommodations: [
            { name: "The Oberoi Udaivilas", type: "Luxury Resort" },
            { name: "Taj Lake Palace", type: "Heritage Hotel" }
        ],
        activities: [
            "Enjoy a Lake Pichola boat ride",
            "Visit City Palace",
            "Explore Saheliyon Ki Bari"
        ]
    },

    "wayanad": {
        accommodations: [
            { name: "Morickap Resort Wayanad", type: "Resort" },
            { name: "Mountain Shadows Resort", type: "Luxury Resort" }
        ],
        activities: [
            "Explore Edakkal Caves",
            "Visit Banasura Sagar Dam",
            "Explore Soochipara Waterfalls"
        ]
    }

};


// Function to display accommodation and activities
function updateDestinationOptions() {

    var selectedDestination = destinationSelect.value;

    // Clear previous accommodation options
    accommodationSelect.innerHTML = "";

    var defaultAccommodation = document.createElement("option");
    defaultAccommodation.value = "";
    defaultAccommodation.textContent = "No Preference";
    accommodationSelect.appendChild(defaultAccommodation);

    // Clear previous activities
    activityOptions.innerHTML = "";

    if (selectedDestination === "" ||
        !destinationInformation[selectedDestination]) {

        var message = document.createElement("p");
        message.textContent = "Select a destination to view its available activities.";
        activityOptions.appendChild(message);

        return;
    }

    var information = destinationInformation[selectedDestination];

    // Display accommodation options
    information.accommodations.forEach(function(accommodation) {

        var option = document.createElement("option");

        option.value = accommodation.name;
        option.textContent =
            accommodation.name + " (" + accommodation.type + ")";

        accommodationSelect.appendChild(option);

    });

    // Display destination-specific activities
    information.activities.forEach(function(activity) {

        var label = document.createElement("label");

        var checkbox = document.createElement("input");

        checkbox.type = "checkbox";
        checkbox.name = "activity";
        checkbox.value = activity;

        label.appendChild(checkbox);
        label.appendChild(document.createTextNode(" " + activity));

        activityOptions.appendChild(label);

    });

}


// Update options whenever the destination changes
destinationSelect.addEventListener("change", updateDestinationOptions);


// Reset destination-specific options when the form is cleared
form.addEventListener("reset", function() {

    setTimeout(function() {
        updateDestinationOptions();
    }, 0);

});


// Trip form submission and validation
form.addEventListener("submit", async function(event) {

    event.preventDefault();

    var name = document.getElementById("fname").value;
    var destination = destinationSelect.value;
    var date = travelDateInput.value;
    var duration = document.getElementById("duration_days").value;
    var budget = document.getElementById("budget").value;
    var adults = document.getElementById("noa").value;
    var children = document.getElementById("noc").value;

    if (name.trim() === "") {
        alert("Please enter your name.");
        return;
    }

    if (destination === "") {
        alert("Please select a destination.");
        return;
    }

    if (date === "") {
        alert("Please select your date of travel.");
        return;
    }

    // Check the minimum 3-day advance travel requirement
    if (date < travelDateInput.min) {
        alert("Please select a travel date at least 3 days from today.");
        return;
    }

    if (duration === "" || Number(duration) < 1) {
        alert("Trip duration should be at least 1 day.");
        return;
    }

    if (budget === "" || Number(budget) < 2000) {
        alert("Budget should be at least Rs. 2000.");
        return;
    }

    if (adults === "" || Number(adults) < 1) {
        alert("Number of adults should be at least 1.");
        return;
    }

    if (children === "" || Number(children) < 0) {
        alert("Number of children cannot be negative.");
        return;
    }

    var totalTravellers = Number(adults) + Number(children);

    var selectedActivities = [];

    document.querySelectorAll(
        'input[name="activity"]:checked'
    ).forEach(function(activity) {
        selectedActivities.push(activity.value);
    });

    try {

        var response = await fetch(form.action, {
            method: "POST",
            body: new FormData(form)
        });

        var data = await response.json();

        if (response.ok && data.success) {

            alert("Your trip plan has been created successfully!");

            var result = document.getElementById("result");
            result.innerHTML = "";

            var heading = document.createElement("h3");
            heading.textContent = "Trip Plan Created!";
            result.appendChild(heading);

            var details = [
                "Hello " + name + "!",
                "Destination: " + destinationSelect.options[
                    destinationSelect.selectedIndex
                ].text,
                "Date of Travel: " + date,
                "Trip Duration: " + data.duration_days + " days",
                "Expected End Date: " + data.expected_end_date,
                "Budget: Rs. " + budget,
                "Total Travellers: " + totalTravellers,

                // Display the accommodation actually assigned by Django.
                "Accommodation: " +
                    (data.accommodation_name || "Not assigned"),

                "Activities: " +
                    (selectedActivities.length > 0
                        ? selectedActivities.join(", ")
                        : "No activities selected"),

                "Status: Your trip has been planned."
            ];

            details.forEach(function(detail) {

                var paragraph = document.createElement("p");
                paragraph.textContent = detail;

                result.appendChild(paragraph);

            });

            form.reset();

        } else {

            alert("Unable to save your trip. Please check the entered details.");

            console.log(data.errors);

        }

    } catch (error) {

        alert("Something went wrong. Please try again.");
        console.log(error);

    }

});
