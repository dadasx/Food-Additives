package com.foodadditiveguide.app

import org.junit.Test
import org.junit.runner.RunWith

@RunWith(org.robolectric.RobolectricTestRunner::class)
@org.robolectric.annotation.Config(sdk=[35])
@org.robolectric.annotation.SQLiteMode(org.robolectric.annotation.SQLiteMode.Mode.NATIVE)
class UploadIndexTest {
    @Test fun nameSearchAndSources() = checkUploadIndex()
}
