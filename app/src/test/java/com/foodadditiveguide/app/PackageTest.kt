package com.foodadditiveguide.app

import org.junit.Assert.assertEquals
import org.junit.Test

class PackageTest {
    @Test fun packageContract() {
        assertEquals("com.foodadditiveguide.app", BuildConfig.APPLICATION_ID)
        assertEquals(10001, BuildConfig.VERSION_CODE)
        assertEquals("1.0.0-preview.2", BuildConfig.VERSION_NAME)
    }
}
