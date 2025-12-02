-- Get tasks from a Things3 list
-- Usage: osascript get_tasks_from_list.applescript "Inbox"

on run argv
    set listName to item 1 of argv

    return getTasksFromList(listName)
end run

on escapeForJSON(sourceText)
    -- Escape backslashes first
    set AppleScript's text item delimiters to "\\"
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\\"
    set sourceText to textItems as text

    -- Escape quotes
    set AppleScript's text item delimiters to "\""
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\""
    set sourceText to textItems as text

    -- Escape newlines (return)
    set AppleScript's text item delimiters to return
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as text

    -- Escape newlines (linefeed)
    set AppleScript's text item delimiters to linefeed
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as text

    -- Reset delimiters
    set AppleScript's text item delimiters to ""
    return sourceText
end escapeForJSON

on getTasksFromList(listName)
    tell application "Things3"
        set taskList to to dos of list listName
        set output to "["
        set itemCount to 0

        repeat with aTodo in taskList
            if itemCount > 0 then
                set output to output & ","
            end if

            set taskId to id of aTodo
            set taskTitle to my escapeForJSON(name of aTodo)
            set taskNotes to my escapeForJSON(notes of aTodo)
            set taskStatus to (status of aTodo) as text

            set taskStart to ""
            try
                set taskStart to (start date of aTodo) as text
            on error
                set taskStart to ""
            end try

            set taskDeadline to ""
            try
                set taskDeadline to (due date of aTodo) as text
            on error
                set taskDeadline to ""
            end try

            set taskStartType to ""
            try
                set taskStartType to (start of aTodo) as text
            on error
                set taskStartType to ""
            end try

            set taskArea to ""
            try
                set areaObj to area of aTodo
                if areaObj is not missing value then
                    set taskArea to my escapeForJSON(name of areaObj)
                end if
            on error
                set taskArea to ""
            end try

            set taskProject to ""
            try
                set projectObj to project of aTodo
                if projectObj is not missing value then
                    set taskProject to my escapeForJSON(name of projectObj)
                end if
            on error
                set taskProject to ""
            end try

            set taskTags to (tag names of aTodo) as text

            set output to output & "{"
            set output to output & "\"uuid\":\"" & taskId & "\","
            set output to output & "\"title\":\"" & taskTitle & "\","
            set output to output & "\"notes\":\"" & taskNotes & "\","
            set output to output & "\"status\":\"" & taskStatus & "\","
            set output to output & "\"start_date\":\"" & taskStart & "\","
            set output to output & "\"deadline\":\"" & taskDeadline & "\","
            set output to output & "\"start\":\"" & taskStartType & "\","
            set output to output & "\"area\":\"" & taskArea & "\","
            set output to output & "\"project\":\"" & taskProject & "\","
            set output to output & "\"tags\":\"" & taskTags & "\""
            set output to output & "}"

            set itemCount to itemCount + 1
        end repeat

        set output to output & "]"
        return output
    end tell
end getTasksFromList
