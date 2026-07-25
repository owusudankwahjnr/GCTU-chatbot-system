Admin Ranks
===========
* 1 -- Super admins
* 2 -- HR Admins
* 3 -- QA Admins
* 4 -- Office admins


Admin Permissions
=================
Office Admins [4]
-----------------
* View ratings of staff in his/her office

QA Admins [3]
-------------
* Can view staff list of all offices
* Can view view reviews of all offices and staff

HR Admins [2]
-------------
* CRUD directorates
* CRUD offices
* CRUD staff (non super_admins)
* CRUD admins (non super_admins)
* CRUD questions
* RD reviews

Super Admins [1]
----------------
* All access except update reviews


Routes
======
Directorates ["/api/v1/directorate"]
-------------------------------------
* '/create'     -- create a new directorate
* '/retrieve'   -- retrieve zero or more directorates
* '/update'     -- update a single directorate
* '/delete'     -- delete a single directorate


Offices ["/api/v1/office"]
--------------------------
* '/create'     -- create a new office
* '/retrieve'   -- retrieve zero or more offices
* '/update'     -- update a single office
* '/delete'     -- delete a single office


Staff ["/api/v1/staff"]
-----------------------
* '/create'     -- create a new staff
* '/retrieve'   -- retrieve zero or more staff
* '/update'     -- update a single staff
* '/delete'     -- delete a single staff


admins ["/api/v1/admin"]
-----------------------
* '/create'     -- create a new admin
* '/retrieve'   -- retrieve zero or more admins
* '/update'     -- update a single admin
* '/delete'     -- delete a single admin


Questions ["/api/v1/question"]
-----------------------------
* '/create'     -- create a new question
* '/retrieve'   -- retrieve zero or more question
* '/update'     -- update a single question
* '/delete'     -- delete a single question


Reviews ["/api/v1/review"]
-----------------------
* '/create'     -- create a new review
* '/retrieve'   -- retrieve zero or more reviews
* '/update'     -- update a single review
* '/delete'     -- delete a single review


Request Arguments
=================
[NB]
----
* Zero arguments for a retrieval returns all records


Directorates 
------------
### Create
* "name" [STR] <required>
* "description" [STR] <required>

### Retrieve <0++>
* "directorate_id" [INT] <optional>
* "name" [STR] <optional>
* "description" [STR] <optional>
* "start_date" [YYYY-MM-DD] <optional>
* "end_date" [YYYY-MM-DD] <optional>

### Update <1++>
* "directorate_id" [INT] <required>
* "name" [STR] <optional>
* "description" [STR] <optional>

### Delete
* "directorate_id" [INT] <required>


Offices 
-------
### Create
* "name" [STR] <required>
* "description" [STR] <required>
* "directorate_id" [INT] <required>

### Retrieve <0++>
* "office_id" [INT] <optional>
* "directorate_id" [INT] <optional>
* "name" [STR] <optional>
* "description" [STR] <optional>
* "start_date" [YYYY-MM-DD] <optional>
* "end_date" [YYYY-MM-DD] <optional>

### Update <1++>
* "office_id" [INT] <required>
* "directorate_id" [INT] <optional>
* "name" [STR] <optional>
* "description" [STR] <optional>

### Delete
* "office_id" [INT] <required>


Staff 
-----
### Create
* "office_id" [INT] <required>
* "title" [STR] <required>
* "first_name" [STR] <required>
* "last_name" [STR] <required>
* "gender" [STR] ["M", "F"] <required>
* "role" [STR] <required>
* "profile_pic" [STR] (default = "no_pic.png") <optional>

### Retrieve <0++>
* "staff_id"        [INT] <optional>
* "office_id"       [INT] <optional>
* "title"           [STR] <optional>
* "first_name"      [STR] <optional>
* "last_name"       [STR] <optional>
* "gender"          [STR] ["M", "F"] <optional>
* "role"            [STR] <optional>
* "is_active"       [BOOL] [true, false] <potional>
* "start_date"      [YYYY-MM-DD] <optional>
* "end_date"        [YYYY-MM-DD] <optional>

### Update <1++>
* "staff_id"    [INT] <required>
* "office_id"   [INT] <optional>
* "title"       [STR] <optional>
* "first_name"  [STR] <optional>
* "last_name"   [STR] <optional>
* "gender"      [STR] ["M", "F"] <optional>
* "role"        [STR] <optional>
* "profile_pic" [STR] <optional>
* "is_active"   [BOOL] [true, false] <potional>

### Delete
* "staff_id"    [INT] <required>


admins 
------
### Create
* "staff_id"    [INT] <required>
* "email"       [STR] <required>
* "password"    [STR] <required>
* "admin_rank"  [STR] <required>

### Retrieve <0++>
* "admin_id"    [INT] <optional>
* "staff_id"    [INT] <optional>
* "email"       [STR] <optional>
* "admin_rank"  [INT] <optional>
* "is_active"   [BOOL] [true, false] <potional>
* "start_date"  [YYYY-MM-DD] <optional>
* "end_date"    [YYYY-MM-DD] <optional>

### Update <1++>
* "admin_id"    [INT] <required>
* "email"       [STR] <optional>
* "password"    [STR] <optional>
* "admin_rank"  [INT] <optional>
* "is_active"   [BOOL] [true, false] <potional>

### Delete
* "admin_id"    [INT] <required>


Questions 
---------
### Create
* "question_text"   [STR] <required>
* "answer_type"     [STR] ['checkbox', 'radio', 'dropdown', 'slider', 'text'] <required>
* "options"         [[STR]<1++>] <required> (if answer_type !== 'text')
* "is_required"     [BOOL] <required>
* "position"        [INT] <required>
* "is_global"       [BOOL] <required>
* "office_id_set"   [[INTs]<1++>] <required> (if !is_global)

### Retrieve <0++>
* "question_id"     [INT] <optional>
* "office_id"       [INT] <optional>
* "question_text"   [INT] <optional>
* "answer_type"     [INT] <optional>
* "is_active"       [BOOL] <optional>
* "is_required"     [BOOL] <optional>
* "is_global"       [BOOL] <optional>
* "position"        [INT] <optional>
* "start_date"      [YYYY-MM-DD] <optional>
* "end_date"        [YYYY-MM-DD] <optional>

### Update <1++>
* "question_id"     [INT] <required>
* "position"        [INT] <optional>
* "is_required"     [BOOL] <optional>
* "is_global"       [BOOL] <optional>
* "is_active"       [BOOL] <optional>
* "office_id_set"   [[INTs]<1++>] <required> (if !is_global)

### Delete
* "question_id" [INT] <required>


Reviews 
-------
### Create
* "office_id" [INT] <required>
* "staff_id" [INT] <required>
* "qna" [{"question_id":answer}<1++>] <required>

### Retrieve <0++>
* "review_id"   [INT] <optional>
* "office_id"   [INT] <optional>
* "staff_id"    [INT] <optional>
* "start_date"  [YYYY-MM-DD] <optional>
* "end_date"    [YYYY-MM-DD] <optional>

### Update
* [NOT-ALLOWED]

### Delete
* "review_id"   [INT] <required>


Response Values
===============
* VALIDATION_ERROR = {
    "success": false,
    "msg": 'Validation error(s)',
    "errors": [
        {
            "field": [STR],
            "value": [ANY],
            "msg": [STR]
        } <1++>
    ]
}

* AUTH_ERROR = {
    "success": false,
    "msg": "Unauthenticated" || "Invalid authentication token" || "Unauthorized"
}

* FORBIDDEN_ERROR = {
    "success": false,
    "msg": [STR]
}

* DB_ERROR = {
    "success": false,
    "msg": [STR]
}

* RETRIEVE_SUCCESS = {
    "success": true,
    "rows": [
        {
            [record_format]
        } <0++>
    ]
}

* CUD_SUCCESS = {
    "success": true,
    "msg": [STR]
}

Directorates 
------------
### Create
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Directorate created successfully"
    => DB_ERROR.msg = "Directorate already exists" || "Directorate creation error"

### Retrieve
* RETRIEVE_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => DB_ERROR.msg = "Directorate(s) retrieval failed"
    => RETRIEVE_SUCCESS.rows.record_format = {
        "directorate_id": [INT],
        "name": [STR],
        "description": [STR],
        "created_at": [STR] [YYY-MM-DD]
    }

### Update
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Directorate updated sucessfully"
    => DB_ERROR.msg = "Directorate update failed"

### Delete
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Directorate deleted sucessfully"
    => DB_ERROR.msg = "Directorate deletion failed" || "Foreign Key Constraint Error"


Offices 
-------
### Create
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Office created successfully"
    => DB_ERROR.msg = "Office already exists" || "Office creation error"

### Retrieve
* RETRIEVE_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => DB_ERROR.msg = "xxx(s) retrieval failed"
    => RETRIEVE_SUCCESS.rows.record_format = {
        "office_id": [INT],
        "directorate_id": [INT],
        "name": [STR],
        "description": [STR],
        "is_active": [BOOL],
        "created_at": [STR] [YYY-MM-DD]
    }
### Update
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Office updated sucessfully"
    => DB_ERROR.msg = "Office update failed"

### Delete
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Office deleted sucessfully"
    => DB_ERROR.msg = "Office deletion failed" || "Foreign Key Constraint Error"


Staff 
-----
### Create
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Staff saved sucessfully"
    => DB_ERROR.msg = "Staff already exists" || "Staff creation error"

### Retrieve
* RETRIEVE_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => DB_ERROR.msg = "xxx(s) retrieval failed"
    => RETRIEVE_SUCCESS.rows.record_format = {
        "staff_id": [INT],
        "office_id": [INT],
        "title": [STR],
        "first_name": [STR],
        "last_name": [STR],
        "gender": [STR] ["M", "F"],
        "role": [STR],
        "profile_pic": [STR],
        "is_active": [BOOL],
        "created_at": [STR] ["YYYY-MM-DD]
    }

### Update
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Staff updated sucessfully"
    => DB_ERROR.msg = "Staff update failed"

### Delete
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Staff deleted sucessfully"
    => DB_ERROR.msg = "Staff deletion failed" || "Foreign Key Constraint Error"



admins 
------
### Create
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Admin saved sucessfully"
    => DB_ERROR.msg = "Admin already exists" || "Admin creation error"

### Retrieve
* RETRIEVE_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => DB_ERROR.msg = "xxx(s) retrieval failed"
    => RETRIEVE_SUCCESS.rows.record_format = {
        "admin_id": [INT],
        "staff_id": [INT],
        "email": [STR],
        "admin_rank": [INT],
        "is_active": [BOOL],
        "created_at": [STR] [YYYY-MM-DD]
    }

### Update
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Admin updated sucessfully"
    => DB_ERROR.msg = "Admin update failed"

### Delete
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Admin deleted sucessfully"
    => DB_ERROR.msg = "Admin deletion failed"



Questions 
---------
### Create
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Question saved sucessfully"
    => DB_ERROR.msg = "Question already exists" || "Question creation error"

### Retrieve
* RETRIEVE_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => DB_ERROR.msg = "xxx(s) retrieval failed"
    => RETRIEVE_SUCCESS.rows.record_format = {
        "question_id": [INT],
        "question_text": [STR],
        "answer_type": [STR],
        "options": [[ANY] <0++>],
        "position": [INT],
        "is_required": [BOOL],
        "is_global": [BOOL],
        "is_active": [BOOL],
        "office_id_set": [[INTs] || []],
        "created_at": [STR] [YYYY-MM-DD]
    }

### Update
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Question updated sucessfully"
    => DB_ERROR.msg = "Question update failed"

### Delete
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Question deactivated sucessfully"
    => DB_ERROR.msg = "Question deactivation failed"



Reviews 
-------
### Create
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Review saved sucessfully"
    => DB_ERROR.msg = "Review creation error" || "Office does not exist"|| "Staff does not exist"

### Retrieve
* RETRIEVE_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => DB_ERROR.msg = "xxx(s) retrieval failed"
    => RETRIEVE_SUCCESS.rows.record_format = {
        "review_id": [INT],
        "staff_id": [INT],
        "office_id": [INT],
        "staff_id": [INT],
        "qna": [{question_id:[ANY]}],
        "created_at": [STR] [YYYY-MM-DD]
    }

### Update
* FORBIDDEN_ERROR
    => FORBIDDEN_ERROR.msg = "Updating review forbidden"

### Delete
* CUD_SUCCESS || VALIDATION_ERROR || AUTH_ERROR || DB_ERROR
    => CUD_SUCCESS.msg = "Review deleted sucessfully"
    => DB_ERROR.msg = "Review deletion failed"


To-Do (Maybe)
=============
* Handle recursive deletion for foreign_key constrained records
* Handle recursive deletion for "foreign_key constrained" review records


END
===
