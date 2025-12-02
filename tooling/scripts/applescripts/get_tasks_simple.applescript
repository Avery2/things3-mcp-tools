-- Simpler version that logs as it goes
-- Usage: osascript get_tasks_simple.applescript "Inbox"

on run argv
    set listName to item 1 of argv

    tell application "Things3"
        set taskList to to dos of list listName
        set taskCount to count of taskList

        log "Found " & taskCount & " tasks in " & listName

        set output to "["
        set itemCount to 0

        repeat with aTodo in taskList
            try
                if itemCount > 0 then
                    set output to output & ","
                end if

                set taskId to id of aTodo
                set taskTitle to name of aTodo

                set output to output & "{"
                set output to output & "\"uuid\":\"" & taskId & "\","
                set output to output & "\"title\":\"" & taskTitle & "\""
                set output to output & "}"

                set itemCount to itemCount + 1

                if itemCount >= 10 then
                    exit repeat
                end if
            on error errMsg
                log "Error processing task: " & errMsg
            end try
        end repeat

        set output to output & "]"
        return output
    end tell
end run
