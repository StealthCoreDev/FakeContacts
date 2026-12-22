"""Country data: operators, number formats and name pools."""
from __future__ import annotations

from .models import Country

IR_M = ["Ali", "Mohammad", "Hossein", "Reza", "Mehdi", "Amir", "Ahmad", "Hassan",
        "Saeed", "Hamid", "Majid", "Mohsen", "Mostafa", "Alireza", "Amirhossein",
        "Javad", "Ebrahim", "Ehsan", "Farhad", "Behzad", "Kamran", "Dariush",
        "Kourosh", "Arash", "Soroush"]
IR_F = ["Fatemeh", "Zahra", "Maryam", "Zeinab", "Sara", "Narges", "Nazanin",
        "Parisa", "Mahsa", "Leila", "Elham", "Sahar", "Shadi", "Bahar", "Donya",
        "Kimia", "Neda", "Samira", "Sanaz", "Yasaman", "Niloufar", "Negar",
        "Shirin", "Anahita", "Marzieh"]
IR_L = ["Hosseini", "Mohammadi", "Rahimi", "Karimi", "Ahmadi", "Rezaei", "Mousavi",
        "Jafari", "Sadeghi", "Ghasemi", "Ebrahimi", "Zare", "Moradi", "Salehi",
        "Bagheri", "Amiri", "Heydari", "Abbasi", "Akbari", "Fathi", "Gholami",
        "Hashemi", "Khosravi", "Nouri", "Rostami", "Sharifi", "Taheri", "Yousefi",
        "Kazemi", "Soltani"]

EG_M = ["Ahmed", "Mohamed", "Mahmoud", "Ali", "Omar", "Youssef", "Mostafa",
        "Ibrahim", "Hassan", "Hussein", "Khaled", "Karim", "Tarek", "Amr",
        "Sherif", "Hesham", "Adel", "Ashraf", "Ayman", "Osama", "Samir", "Sayed",
        "Nabil", "Magdy", "Mina"]
EG_F = ["Fatma", "Aya", "Mariam", "Sara", "Nour", "Salma", "Hana", "Mona", "Heba",
        "Dina", "Rania", "Yasmin", "Nada", "Shimaa", "Amira", "Doaa", "Esraa",
        "Ghada", "Hala", "Laila", "Magda", "Nagwa", "Rasha", "Zeinab", "Farida"]
EG_L = ["Hassan", "Ibrahim", "Mohamed", "Ahmed", "Ali", "Mahmoud", "Abdelrahman",
        "Abdelaziz", "Abdullah", "Mostafa", "Kamel", "Farouk", "Fahmy", "Fawzy",
        "Shafik", "Sabry", "Naguib", "Mahfouz", "Mansour", "Metwally", "Mourad",
        "Rizk", "Zaki", "Saleh", "Salem", "Elsayed", "Elmasry", "Elgendy",
        "Gaber", "Hegazy"]

IL_M = ["David", "Moshe", "Yosef", "Avraham", "Yitzhak", "Yaakov", "Ariel", "Noam",
        "Itai", "Uri", "Omer", "Daniel", "Yonatan", "Michael", "Eitan", "Nadav",
        "Guy", "Tal", "Shai", "Lior", "Eyal", "Avi", "Shlomo", "Yehuda", "Meir"]
IL_F = ["Sarah", "Rachel", "Leah", "Rivka", "Miriam", "Tamar", "Michal", "Noa",
        "Maya", "Yael", "Shira", "Talia", "Adi", "Dana", "Hila", "Keren", "Liat",
        "Mor", "Neta", "Orit", "Ronit", "Sigal", "Vered", "Yifat", "Anat"]
IL_L = ["Cohen", "Levi", "Mizrahi", "Peretz", "Biton", "Dahan", "Azulay",
        "Avraham", "Friedman", "Katz", "Shapiro", "Goldberg", "Rosenberg", "Stern",
        "Weiss", "Klein", "Schwartz", "Barak", "Shahar", "Alon", "Ben-David",
        "Hadad", "Ohayon", "Amsalem", "Sharabi", "Vaknin", "Yosef", "Gabai",
        "Amram", "Dror"]

US_M = ["James", "Michael", "Robert", "John", "David", "William", "Richard",
        "Joseph", "Thomas", "Christopher", "Daniel", "Matthew", "Anthony", "Mark",
        "Steven", "Andrew", "Joshua", "Kevin", "Brian", "Ryan", "Jacob",
        "Nicholas", "Tyler", "Brandon", "Aaron"]
US_F = ["Mary", "Jennifer", "Linda", "Elizabeth", "Patricia", "Barbara", "Susan",
        "Jessica", "Sarah", "Karen", "Lisa", "Nancy", "Ashley", "Kimberly",
        "Emily", "Donna", "Michelle", "Amanda", "Melissa", "Stephanie", "Rebecca",
        "Laura", "Nicole", "Rachel", "Samantha"]
US_L = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
        "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
        "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
        "Lee", "Perez", "Thompson", "White", "Harris", "Clark", "Lewis", "Walker",
        "Hall", "Allen"]

RU_M = ["Alexander", "Alexey", "Andrey", "Anton", "Artem", "Boris", "Vadim",
        "Valery", "Vasily", "Viktor", "Vitaly", "Vladimir", "Denis", "Dmitry",
        "Evgeny", "Ivan", "Igor", "Ilya", "Kirill", "Konstantin", "Mikhail",
        "Nikita", "Nikolay", "Pavel", "Sergey"]
RU_F = ["Anna", "Maria", "Elena", "Natalia", "Olga", "Tatiana", "Irina",
        "Svetlana", "Ekaterina", "Yulia", "Daria", "Alina", "Polina", "Victoria",
        "Anastasia", "Ksenia", "Galina", "Ludmila", "Nina", "Tamara", "Vera",
        "Nadezhda", "Marina", "Sofia", "Alexandra"]
RU_L = ["Ivanov", "Smirnov", "Kuznetsov", "Popov", "Sokolov", "Lebedev", "Kozlov",
        "Novikov", "Morozov", "Petrov", "Volkov", "Solovyov", "Vasiliev",
        "Zaitsev", "Pavlov", "Semenov", "Golubev", "Vinogradov", "Bogdanov",
        "Fedorov", "Mikhailov", "Belyaev", "Tarasov", "Belov", "Komarov",
        "Orlov", "Kiselev", "Makarov", "Andreev", "Nikitin"]

COUNTRIES: dict[str, Country] = {
    "ir": Country("ir", "Iran", "🇮🇷", "98", 10, "### ### ####", {
        "mci": ("MCI (Hamrah Aval)", ["910", "911", "912", "913", "914", "915",
                                      "916", "917", "918", "919", "990", "991",
                                      "992", "993", "994"]),
        "mtn": ("MTN Irancell", ["901", "902", "903", "904", "905", "930", "933",
                                 "935", "936", "937", "938", "939"]),
        "rtl": ("Rightel", ["920", "921", "922", "923"]),
        "sht": ("Shatel Mobile", ["998"]),
    }, IR_M, IR_F, IR_L),
    "eg": Country("eg", "Egypt", "🇪🇬", "20", 10, "### ### ####", {
        "vodafone": ("Vodafone", ["10"]),
        "etisalat": ("Etisalat", ["11"]),
        "orange": ("Orange", ["12"]),
        "we": ("WE", ["15"]),
    }, EG_M, EG_F, EG_L),
    "il": Country("il", "Israel", "🇮🇱", "972", 9, "##-###-####", {
        "pelephone": ("Pelephone", ["50"]),
        "cellcom": ("Cellcom", ["52"]),
        "hot": ("Hot Mobile", ["53"]),
        "partner": ("Partner", ["54"]),
        "golan": ("Golan Telecom", ["58"]),
        "other": ("Other", ["55", "59"]),
    }, IL_M, IL_F, IL_L),
    "us": Country("us", "USA", "🇺🇸", "1", 10, "(###) ###-####", {
        "east": ("East", ["201", "202", "203", "212", "215", "216", "301", "305",
                          "315", "347", "404", "412", "516", "561", "617", "646",
                          "718", "917", "954"]),
        "central": ("Central", ["214", "312", "313", "314", "469", "504", "512",
                                "615", "704", "713", "773", "832", "901"]),
        "west": ("West", ["206", "213", "303", "310", "323", "408", "415", "424",
                          "480", "503", "510", "602", "619", "626", "650", "702",
                          "818", "916", "971"]),
    }, US_M, US_F, US_L),
    "ru": Country("ru", "Russia", "🇷🇺", "7", 10, "### ###-##-##", {
        "mts": ("MTS", ["910", "911", "912", "913", "914", "915", "916", "917",
                        "918", "919", "980", "981", "982", "983", "984", "985",
                        "986", "987", "988", "989"]),
        "beeline": ("Beeline", ["903", "905", "906", "909", "960", "961", "962",
                                "963", "964", "965", "966", "967", "968"]),
        "megafon": ("MegaFon", ["920", "921", "922", "923", "924", "925", "926",
                                "927", "928", "929", "930", "931", "932", "933",
                                "934", "936", "937", "938"]),
        "tele2": ("Tele2", ["900", "901", "902", "904", "908", "950", "951",
                            "952", "953", "991", "992", "993", "994", "995",
                            "996", "999"]),
    }, RU_M, RU_F, RU_L),
}
