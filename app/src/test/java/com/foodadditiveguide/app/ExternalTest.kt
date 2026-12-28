package com.foodadditiveguide.app

import org.junit.Assert.*
import org.junit.Test

class ExternalTest {
    @Test fun officialHostsOnly() {
        assertTrue(officialLink("https://data.gov.tw/dataset/9640"))
        for (url in listOf("http://data.gov.tw","https://data.gov.tw.example.com","https://data.gov.tw@other.example",
            "https://example.com@data.gov.tw","https://data.gov.tw:444","file:///data","javascript:alert(1)")) {
            assertFalse(officialLink(url))
        }
    }
}
