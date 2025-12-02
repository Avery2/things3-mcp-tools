-- Get limited number of tasks from a Things3 list
-- Usage: osascript get_tasks_limited.applescript "Inbox" 10

on run argv
    set listName to item 1 of argv
    set maxTasks to 10
    if (count of argv) > 1 then
        set maxTasks to (item 2 of argv) as integer
    end if

    return getTasksFromList(listName, maxTasks)
end run

on safeString(val)
    try
        if val is missing value or val is "" then
            return ""
        else
            return val as string
        end if
    on error
        return ""
    end try
end safeString

on escapeForJSON(sourceText)
    set sourceText to my safeString(sourceText)

    set AppleScript's text item delimiters to "\\"
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\\"
    set sourceText to textItems as text

    set AppleScript's text item delimiters to "\""
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\""
    set sourceText to textItems as text

    set AppleScript's text item delimiters to return
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as text

    set AppleScript's text item delimiters to linefeed
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as text

    set AppleScript's text item delimiters to ""
    return sourceText
end escapeForJSON

on getTasksFromList(listName, maxTasks)
    tell application "Things3"
        set taskList to to dos of list listName
        set output to "["
        set itemCount to 0

        repeat with aTodo in taskList
            try
                if itemCount > 0 then
                    set output to output & ","
                end if

                set taskId to id of aTodo
                set taskTitle to my escapeForJSON(name of aTodo)
                set taskNotes to my escapeForJSON(notes of aTodo)

                -- Handle enum/special types without passing to functions
                try
                    set taskStatus to (status of aTodo) as string
                on error
                    set taskStatus to ""
                end try

                try
                    set taskStart to (start date of aTodo) as string
                on error
                    set taskStart to ""
                end try

                try
                    set taskDeadline to (due date of aTodo) as string
                on error
                    set taskDeadline to ""
                end try

                try
                    set taskStartType to (start of aTodo) as string
                on error
                    set taskStartType to ""
                end try

                set taskArea to ""
                try
                    set areaObj to area of aTodo
                    if areaObj is not missing value then
                        set taskArea to my escapeForJSON(name of areaObj)
                    end if
                end try

                set taskProject to ""
                try
                    set projectObj to project of aTodo
                    if projectObj is not missing value then
                        set taskProject to my escapeForJSON(name of projectObj)
                    end if
                end try

                set taskTagsList to tag names of aTodo
                set oldDelims to AppleScript's text item delimiters
                set AppleScript's text item delimiters to ","
                set taskTags to taskTagsList as text
                set AppleScript's text item delimiters to oldDelims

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

                if itemCount >= maxTasks then
                    exit repeat
                end if
            on error errMsg
                log "Error processing task: " & errMsg
            end try
        end repeat

        set output to output & "]"
        return output
    end tell
end getTasksFromList
