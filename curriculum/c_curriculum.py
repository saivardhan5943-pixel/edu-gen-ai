"""
EduGenius AI - Comprehensive C Programming Curriculum Registry
Covers 19 modules and 262 lessons from introduction to compilers to memory architecture, pointers, and systems programming.
"""

C_MODULES = [
    {
        "module_order": 1,
        "module_title": "Module 1: Introduction to C",
        "difficulty": "Beginner",
        "description": "History of C, compilation pipeline (preprocessor, compiler, assembler, linker), and foundational I/O.",
        "lessons": [
            "Introduction to Programming",
            "Programming Languages",
            "Introduction to C",
            "History and Features of C",
            "Applications of C",
            "Installing a Compiler",
            "IDE Setup",
            "First C Program",
            "Structure of a C Program",
            "Compilation Process",
            "Preprocessor",
            "Compiler",
            "Assembler",
            "Linker",
            "Execution",
            "Comments",
            "printf()",
            "scanf()"
        ]
    },
    {
        "module_order": 2,
        "module_title": "Module 2: Variables and Data Types",
        "difficulty": "Beginner",
        "description": "Memory allocation for variables, primitive data types, sizes, signed/unsigned modifiers, type casting, and format specifiers.",
        "lessons": [
            "Variables",
            "Constants",
            "Keywords",
            "Identifiers",
            "Data Types",
            "int",
            "char",
            "float",
            "double",
            "void",
            "Data Type Sizes",
            "sizeof Operator",
            "Signed and Unsigned Types",
            "Short and Long Types",
            "Type Conversion",
            "Type Casting",
            "Format Specifiers"
        ]
    },
    {
        "module_order": 3,
        "module_title": "Module 3: Operators",
        "difficulty": "Beginner",
        "description": "Arithmetic, relational, logical, bitwise, assignment, and ternary operators, with evaluation precedence and associativity.",
        "lessons": [
            "Arithmetic Operators",
            "Relational Operators",
            "Logical Operators",
            "Assignment Operators",
            "Increment and Decrement",
            "Bitwise Operators",
            "Conditional Operator",
            "Special Operators",
            "Operator Precedence",
            "Operator Associativity"
        ]
    },
    {
        "module_order": 4,
        "module_title": "Module 4: Decision Making",
        "difficulty": "Beginner",
        "description": "Control flow branching via if, if-else, nested if, else-if ladder, switch statements, and conditional expressions.",
        "lessons": [
            "if",
            "if-else",
            "Nested if",
            "else-if Ladder",
            "switch",
            "Nested switch",
            "Conditional Expressions",
            "Decision-Making Problems"
        ]
    },
    {
        "module_order": 5,
        "module_title": "Module 5: Loops",
        "difficulty": "Beginner",
        "description": "Repetitive execution via for, while, and do-while loops, nested loops, break, continue, goto, and pattern-based programming.",
        "lessons": [
            "Introduction to Loops",
            "for Loop",
            "while Loop",
            "do-while Loop",
            "Nested Loops",
            "Infinite Loops",
            "break",
            "continue",
            "goto",
            "Loop-Based Problems",
            "Pattern Programming"
        ]
    },
    {
        "module_order": 6,
        "module_title": "Module 6: Functions",
        "difficulty": "Intermediate",
        "description": "Modular design, function declarations, definitions, call by value vs reference, recursion, scope, and storage classes.",
        "lessons": [
            "Introduction to Functions",
            "Function Declaration",
            "Function Definition",
            "Function Calling",
            "Parameters",
            "Arguments",
            "Return Values",
            "Call by Value",
            "Understanding Pointer-Based Parameter Passing",
            "Function Types",
            "Recursive Functions",
            "Recursion",
            "Scope",
            "Local Variables",
            "Global Variables",
            "Static Variables",
            "Storage Classes",
            "Modular Programming"
        ]
    },
    {
        "module_order": 7,
        "module_title": "Module 7: Arrays",
        "difficulty": "Beginner",
        "description": "Contiguous memory structures, 1D and 2D arrays, matrix arithmetic, array searching, and sorting.",
        "lessons": [
            "Introduction to Arrays",
            "One-Dimensional Arrays",
            "Array Declaration",
            "Array Initialization",
            "Array Traversal",
            "Array Operations",
            "Searching",
            "Sorting",
            "Two-Dimensional Arrays",
            "Matrix Operations",
            "Multidimensional Arrays",
            "Array-Based Problems"
        ]
    },
    {
        "module_order": 8,
        "module_title": "Module 8: Strings",
        "difficulty": "Beginner",
        "description": "Null-terminated character arrays, string input/output, manual manipulation, and standard string.h library functions.",
        "lessons": [
            "Introduction to Strings",
            "Character Arrays",
            "String Initialization",
            "Null Terminator",
            "String Input and Output",
            "String Length",
            "String Copy",
            "String Concatenation",
            "String Comparison",
            "String Functions",
            "String Manipulation",
            "String Programming Problems"
        ]
    },
    {
        "module_order": 9,
        "module_title": "Module 9: Pointers",
        "difficulty": "Intermediate",
        "description": "Direct memory referencing, address-of and dereference operators, pointer arithmetic, void/null/dangling pointers, and const qualifiers.",
        "lessons": [
            "Introduction to Pointers",
            "Memory Addresses",
            "Pointer Declaration",
            "Pointer Initialization",
            "Dereferencing",
            "Address Operator",
            "Pointer Arithmetic",
            "Pointer and Arrays",
            "Pointer and Strings",
            "Pointer to Pointer",
            "Double Pointers",
            "Pointers to Functions",
            "Void Pointers",
            "Null Pointers",
            "Dangling Pointers",
            "Wild Pointers",
            "Const Pointers",
            "Pointer-Based Programming Problems"
        ]
    },
    {
        "module_order": 10,
        "module_title": "Module 10: Arrays and Pointers",
        "difficulty": "Intermediate",
        "description": "Equivalence and decay between arrays and pointers, multi-dimensional array pointer indexing, and arrays of pointers.",
        "lessons": [
            "Relationship Between Arrays and Pointers",
            "Array Decay",
            "Pointer Traversal",
            "Pointer Arithmetic",
            "Passing Arrays to Functions",
            "Multidimensional Array Pointers",
            "Pointer to an Array",
            "Array of Pointers",
            "Pointer-Based String Handling"
        ]
    },
    {
        "module_order": 11,
        "module_title": "Module 11: Dynamic Memory Allocation",
        "difficulty": "Intermediate",
        "description": "Heap memory management via malloc, calloc, realloc, and free, detecting leaks, and managing dynamic arrays.",
        "lessons": [
            "Introduction to Dynamic Memory",
            "Stack vs Heap",
            "malloc()",
            "calloc()",
            "realloc()",
            "free()",
            "Memory Allocation",
            "Memory Deallocation",
            "Memory Leaks",
            "Dangling Pointers",
            "Dynamic Arrays",
            "Dynamic Memory Problems"
        ]
    },
    {
        "module_order": 12,
        "module_title": "Module 12: Structures and Unions",
        "difficulty": "Intermediate",
        "description": "Heterogeneous composite data types, struct member access, nested structs, pointers to structs, typedef, unions, and bit fields.",
        "lessons": [
            "Introduction to Structures",
            "Structure Declaration",
            "Structure Initialization",
            "Accessing Members",
            "Nested Structures",
            "Arrays of Structures",
            "Structures and Functions",
            "Pointers to Structures",
            "typedef",
            "Unions",
            "Structures vs Unions",
            "Enumerations",
            "Bit Fields"
        ]
    },
    {
        "module_order": 13,
        "module_title": "Module 13: File Handling",
        "difficulty": "Intermediate",
        "description": "Persistent secondary storage operations: file streams, text vs binary modes, fprintf, fscanf, fread, fwrite, and random seek.",
        "lessons": [
            "Introduction to Files",
            "File Pointers",
            "fopen()",
            "fclose()",
            "File Modes",
            "Reading Files",
            "Writing Files",
            "fprintf()",
            "fscanf()",
            "fgetc()",
            "fputc()",
            "fgets()",
            "fputs()",
            "fread()",
            "fwrite()",
            "Binary Files",
            "Text Files",
            "File Positioning",
            "fseek()",
            "ftell()",
            "rewind()",
            "File-Based Projects"
        ]
    },
    {
        "module_order": 14,
        "module_title": "Module 14: Preprocessor and Header Files",
        "difficulty": "Intermediate",
        "description": "Macro expansion, function-like macros, conditional compilation guards, and building multi-file modular header files.",
        "lessons": [
            "Preprocessor",
            "#include",
            "#define",
            "Macros",
            "Function-Like Macros",
            "Conditional Compilation",
            "#ifdef",
            "#ifndef",
            "#if",
            "#endif",
            "Header Files",
            "Creating User-Defined Header Files"
        ]
    },
    {
        "module_order": 15,
        "module_title": "Module 15: Advanced C Concepts",
        "difficulty": "Advanced",
        "description": "Process memory segmentation (text, data, BSS, stack, heap), volatile/restrict, bit manipulation, endianness, argc/argv, and callbacks.",
        "lessons": [
            "Memory Layout of C Programs",
            "Stack Memory",
            "Heap Memory",
            "Static Memory",
            "Dynamic Memory",
            "Storage Classes",
            "const",
            "volatile",
            "restrict",
            "Bit Manipulation",
            "Endianness",
            "Command-Line Arguments",
            "argc",
            "argv",
            "Function Pointers",
            "Callbacks",
            "Pointer Safety",
            "Undefined Behavior",
            "Common Memory Errors",
            "Debugging"
        ]
    },
    {
        "module_order": 16,
        "module_title": "Module 16: Data Structures Using C",
        "difficulty": "Advanced",
        "description": "Self-referential structs, linked lists (singly, doubly, circular), stacks, queues, binary search trees, and hash tables.",
        "lessons": [
            "Introduction to Data Structures",
            "Linked Lists",
            "Singly Linked List",
            "Doubly Linked List",
            "Circular Linked List",
            "Stack",
            "Queue",
            "Circular Queue",
            "Priority Queue",
            "Trees",
            "Binary Trees",
            "Binary Search Trees",
            "Graphs",
            "Graph Representations",
            "BFS",
            "DFS",
            "Hash Tables"
        ]
    },
    {
        "module_order": 17,
        "module_title": "Module 17: Algorithms Using C",
        "difficulty": "Advanced",
        "description": "Big-O asymptotic bounds, linear and binary searching, sorting algorithms (bubble, selection, insertion, merge, quick), and divide-and-conquer.",
        "lessons": [
            "Complexity Analysis",
            "Big-O Notation",
            "Linear Search",
            "Binary Search",
            "Bubble Sort",
            "Selection Sort",
            "Insertion Sort",
            "Merge Sort",
            "Quick Sort",
            "Recursion",
            "Divide and Conquer",
            "Basic Algorithm Design"
        ]
    },
    {
        "module_order": 18,
        "module_title": "Module 18: C Development and Debugging",
        "difficulty": "Advanced",
        "description": "Compiler warning flags (-Wall -Wextra), GDB debugging workflows, memory sanitizer checks, Makefiles, and modular multi-source builds.",
        "lessons": [
            "Compiler Warnings",
            "Debugging",
            "GCC",
            "GDB",
            "Memory Debugging",
            "Testing",
            "Code Organization",
            "Header Files",
            "Multiple Source Files",
            "Build Process",
            "Make Basics",
            "Best Coding Practices"
        ]
    },
    {
        "module_order": 19,
        "module_title": "Module 19: C Practical Projects",
        "difficulty": "Advanced",
        "description": "End-to-end practical C development projects reinforcing low-level programming, file systems, memory pointers, and data structures.",
        "lessons": [
            "Number Guessing Game",
            "Calculator",
            "Student Records",
            "Library Management",
            "Banking System",
            "Contact Management",
            "File-Based Inventory System",
            "Employee Management",
            "Dynamic Memory-Based Application",
            "Linked List Application",
            "Final C Capstone Project"
        ]
    }
]
