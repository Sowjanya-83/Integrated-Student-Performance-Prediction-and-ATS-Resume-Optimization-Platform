DEGREES = {
    "BA": {
        "fullName": "Bachelor of Arts",
        "subjectsBySemester": {
            "1": ["English Literature", "History", "Political Science", "Sociology", "Economics"],
            "2": ["Philosophy", "Cultural Studies", "Psychology", "Journalism", "Media Studies"],
            "3": ["Creative Writing", "Political Theory", "Sociology of India", "Art History", "Environmental Studies"],
            "4": ["Contemporary Literature", "Public Administration", "Gender Studies", "Ethics", "Cultural Anthropology"],
            "5": ["Literary Criticism", "International Relations", "Social Research Methods", "Indian Economy", "Philosophy of Science"],
            "6": ["Modern History", "Film Studies", "Urban Sociology", "Development Studies", "Literary Theory"],
        },
    },
    "BCA": {
        "fullName": "Bachelor of Computer Applications",
        "subjectsBySemester": {
            "1": ["Mathematics", "Programming in C", "Data Structures", "Database Management Systems", "Computer Networks", "Operating Systems"],
            "2": ["Object Oriented Programming", "Discrete Mathematics", "Web Technologies", "Software Engineering", "Digital Logic"],
            "3": ["Data Mining", "Computer Graphics", "Operating Systems II", "Java Programming", "Internet Technologies"],
            "4": ["Mobile Application Development", "Cloud Computing", "Database Administration", "Python Programming", "Information Security"],
            "5": ["Machine Learning", "Big Data Analytics", "Software Testing", "Computer Architecture", "Human Computer Interaction"],
            "6": ["Project Work", "Cyber Security", "Artificial Intelligence", "Entrepreneurship", "Advanced Web Development"],
        },
    },
    "BCOM": {
        "fullName": "Bachelor of Commerce",
        "subjectsBySemester": {
            "1": ["Accountancy", "Business Studies", "Economics", "Business Statistics", "Corporate Law"],
            "2": ["Income Tax", "Auditing", "Business Law", "Cost Accounting", "Management Principles"],
            "3": ["Financial Reporting", "Marketing Management", "Corporate Finance", "Business Research Methods", "Banking"],
            "4": ["Business Ethics", "Human Resource Management", "International Business", "E-Commerce", "Tax Planning"],
            "5": ["Investment Analysis", "Entrepreneurship", "Retail Management", "Risk Management", "Business Communication"],
            "6": ["Strategic Management", "Financial Markets", "Project Work", "Insurance", "Business Analytics"],
        },
    },
    "BSC": {
        "fullName": "Bachelor of Science",
        "subjectsBySemester": {
            "1": ["Physics", "Chemistry", "Mathematics", "Biology", "Environmental Science"],
            "2": ["Organic Chemistry", "Cell Biology", "Statistics", "Computer Applications", "Environmental Studies"],
            "3": ["Microbiology", "Genetics", "Analytical Chemistry", "Ecology", "Biophysics"],
            "4": ["Biochemistry", "Molecular Biology", "Quantum Mechanics", "Plant Science", "Oceanography"],
            "5": ["Immunology", "Genomics", "Environmental Chemistry", "Astrophysics", "Statistics for Science"],
            "6": ["Biotechnology", "Nanotechnology", "Research Project", "Climate Science", "Advanced Mathematics"],
        },
    },
    "BBA": {
        "fullName": "Bachelor of Business Administration",
        "subjectsBySemester": {
            "1": ["Principles of Management", "Marketing Management", "Financial Accounting", "Business Economics", "Human Resource Management"],
            "2": ["Organizational Behavior", "Business Communication", "Quantitative Techniques", "Business Law", "Entrepreneurship"],
            "3": ["Financial Management", "Operations Management", "Retail Management", "Corporate Governance", "Business Analytics"],
            "4": ["Strategic Management", "International Business", "Leadership Skills", "Project Management", "E-Commerce"],
            "5": ["Digital Marketing", "Supply Chain Management", "Investment Analysis", "Customer Relationship Management", "Ethics"],
            "6": ["Business Research", "Consultancy Project", "Change Management", "Innovation Management", "Business Intelligence"],
        },
    },
}

DEGREE_ORDER = ["BA", "BCA", "BCOM", "BSC", "BBA"]

def get_subjects(degree_code, semester=1):
    degree = DEGREES.get(degree_code, {})
    if "subjectsBySemester" in degree:
        return degree["subjectsBySemester"].get(str(semester), degree["subjectsBySemester"].get("1", []))
    return degree.get("subjects", [])
