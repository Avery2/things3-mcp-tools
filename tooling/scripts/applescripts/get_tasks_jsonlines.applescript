-- Get tasks as JSON Lines (one JSON object per line)
-- Usage: osascript get_tasks_jsonlines.applescript "Inbox"

on run argv
    set listName to item 1 of argv

    tell application "Things3"
        set taskList to to dos of list listName

        repeat with aTodo in taskList
            try
                set taskId to id of aTodo
                set taskTitle to my escapeJSON(name of aTodo)
                set taskNotes to my escapeJSON(notes of aTodo)

                -- Get status
                set taskStatus to ""
                try
                    set taskStatus to (status of aTodo) as string
                end try

                -- Get dates
                set taskStart to ""
                try
                    set startDateObj to start date of aTodo
                    if startDateObj is not missing value then
                        set taskStart to startDateObj as string
                    end if
                end try

                set taskDeadline to ""
                try
                    set deadlineObj to due date of aTodo
                    if deadlineObj is not missing value then
                        set taskDeadline to deadlineObj as string
                    end if
                end try

                set taskStartType to ""
                try
                    set startObj to start of aTodo
                    if startObj is not missing value then
                        set taskStartType to startObj as string
                    end if
                end try

                -- Get area
                set taskArea to ""
                try
                    set areaObj to area of aTodo
                    if areaObj is not missing value then
                        set taskArea to my escapeJSON(name of areaObj)
                    end if
                end try

                -- Get project
                set taskProject to ""
                try
                    set projectObj to project of aTodo
                    if projectObj is not missing value then
                        set taskProject to my escapeJSON(name of projectObj)
                    end if
                end try

                -- Get tags
                set taskTags to ""
                try
                    set taskTagsList to tag names of aTodo
                    if (count of taskTagsList) > 0 then
                        set oldDelims to AppleScript's text item delimiters
                        set AppleScript's text item delimiters to ","
                        set taskTags to taskTagsList as string
                        set AppleScript's text item delimiters to oldDelims
                    end if
                end try

                -- Build single line JSON
                set jsonLine to "{\"uuid\":\"" & taskId & "\",\"title\":\"" & taskTitle & "\",\"notes\":\"" & taskNotes & "\",\"status\":\"" & taskStatus & "\",\"start_date\":\"" & taskStart & "\",\"deadline\":\"" & taskDeadline & "\",\"start\":\"" & taskStartType & "\",\"area\":\"" & taskArea & "\",\"project\":\"" & taskProject & "\",\"tags\":\"" & taskTags & "\"}"
                log jsonLine
            end try
        end repeat

        return "Done"
    end tell
end run

on escapeJSON(sourceText)
    if sourceText is missing value then
        return ""
    end if

    set sourceText to sourceText as string

    -- Escape backslashes first
    set AppleScript's text item delimiters to "\\"
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\\"
    set sourceText to textItems as string

    -- Escape quotes
    set AppleScript's text item delimiters to "\""
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\\""
    set sourceText to textItems as string

    -- Escape newlines (return)
    set AppleScript's text item delimiters to return
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as string

    -- Escape newlines (linefeed)
    set AppleScript's text item delimiters to linefeed
    set textItems to text items of sourceText
    set AppleScript's text item delimiters to "\\n"
    set sourceText to textItems as string

    -- Reset delimiters
    set AppleScript's text item delimiters to ""
    return sourceText
end escapeJSON
