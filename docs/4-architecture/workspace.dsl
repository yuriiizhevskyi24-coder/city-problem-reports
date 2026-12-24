workspace "CityFix" "A system for reporting and resolving city infrastructure problems." {

    model {
        resident = person "Resident" "Submits problem reports and tracks their status."
        worker = person "City Service Worker" "Reviews problem reports and manages their resolution."

        cityFix = softwareSystem "CityFix" "Manages reports about city infrastructure problems." {
            webApp = container "Web App" "Allows residents to submit reports and workers to manage their resolution." "HTML, JavaScript" "Browser"
            api = container "API" "Validates reports, applies business rules and manages report status." "Python, Flask"
            database = container "Database" "Stores users, reports, categories, locations, attachments and status history." "SQLite" "Database"
        }

        mapsService = softwareSystem "Maps Service" "Validates the location of reported problems." "External"

        resident -> webApp "Submits reports and tracks their status"
        worker -> webApp "Reviews reports and manages resolution"

        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> mapsService "Validates problem location" "HTTPS"
    }

    views {
        systemContext cityFix "context" {
            include *
            autolayout tb
        }

        container cityFix "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }

            element "Software System" {
                background #1168bd
                color #ffffff
            }

            element "External" {
                background #8a8a8a
                color #ffffff
            }

            element "Container" {
                background #438dd5
                color #ffffff
            }

            element "Database" {
                shape Cylinder
            }

            element "Browser" {
                shape WebBrowser
            }
        }
    }
}