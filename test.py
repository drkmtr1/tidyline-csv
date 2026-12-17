"""Browser tests. Set CHROMIUM_PATH to use a custom browser binary."""
import csv
import io
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

def checks():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
        page = browser.new_page(viewport={'width':1400,'height':950})
        page.set_default_timeout(2500)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(Path(__file__).with_name('index.html').as_uri())
        assert page.locator('.record').count() == 8
        page.click('#approve')
        page.click('#undo')
        assert page.locator('ins').first.text_content() == 'Linen apron'
        page.click('.record[data-row="2"]')
        page.click('[data-jump]')
        assert page.inner_text('#review h2') == 'Row 09'
        page.click('#hold')
        page.click('#reset')
        page.click('#proceed')
        page.click('#rules')
        page.uncheck('#spaces')
        page.click('#apply')
        assert page.locator('ins').first.text_content() == 'Linen   apron'

        def upload(text):
            page.set_input_files('#file', {'name':'trial.csv','mimeType':'text/csv','buffer':text.encode()})

        def rows(button):
            with page.expect_download() as result:
                page.click(button)
            return list(csv.reader(io.StringIO(result.value.path().read_text(encoding='utf-8-sig'))))

        upload('id,product,email\r\n001," Hi,  there ",a@EXAMPLE.ORG\n002,"A""B",u@test.example\n003,"a\nb",b@test.example\n004,=2+2,foo@test.example')
        page.click('#approve')
        page.click('#approve')
        page.click('#export')
        ready = rows('#ready')
        assert ready[1:] == [['001','Hi, there','a@example.org'],['002','A"B','u@test.example'],['003','a\nb','b@test.example'],['004',"'=2+2",'foo@test.example']]
        assert len(rows('#issues')) == 5
        page.click('#out [data-close]')
        upload('x,y\n1')
        page.wait_for_selector('#notice:visible')
        assert 'trial.csv' in page.inner_text('#meta')
        page.click('#edit')
        page.fill('#v1','<img src=x>')
        page.click('#save')
        assert page.locator('img').count() == 0
        page.click('#sample')
        page.click('#proceed')
        for width in (360,390,768,1024,1280):
            page.set_viewport_size({'width':width,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        browser.close()
        print('Tidyline browser checks passed')

if __name__ == '__main__':
    checks()
