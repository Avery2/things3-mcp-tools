-- Test with tags
on run argv
    set listName to item 1 of argv

    tell application "Things3"
        set taskList to to dos of list listName

        set output to "["
        set itemCount to 0

        repeat with aTodo in taskList
            if itemCount > 0 then
                set output to output & ","
            end if

            set taskId to id of aTodo
            set taskTitle to name of aTodo

            -- Get tags as comma-separated string
            set taskTagsList to tag names of aTodo
            set AppleScript's text item delimiters to ","
            set taskTags to taskTagsList as text
            set AppleScript's text item delimiters to ""

            set output to output & "{"
            set output to output & "\"uuid\":\"" & taskId & "\","
            set output to output & "\"title\":\"" & taskTitle & "\","
            set output to output & "\"tags\":\"" & taskTags & "\""
            set output to output & "}"

            set itemCount to itemCount + 1

            if itemCount >= 5 then
                exit repeat
            end if
        end repeat

        set output to output & "]"
        return output
    end tell
end run
