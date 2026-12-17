"""Browser tests. Set CHROMIUM_PATH to use a custom browser binary."""
import csv
import io
import json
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
        page.set_viewport_size({'width':1400,'height':950})
        page.reload()

        def counts():
            return [int(x) for x in page.locator('#legend b').all_text_contents()]

        def snap():
            page.click('#export')
            with page.expect_download() as result:
                page.click('#saveSession')
            obj = json.loads(result.value.path().read_text(encoding='utf-8'))
            page.click('#out [data-close]')
            return obj

        def resume(obj):
            page.set_input_files('#sessionFile', {
                'name':'saved.json', 'mimeType':'application/json',
                'buffer':json.dumps(obj).encode()
            })

        def change_field(index, value):
            page.click('#edit')
            page.fill('#v' + str(index),value)
            page.click('#save')

        # All six sample proposals can be reviewed in one batch and undone together.
        assert counts() == [22,14,0]
        page.click('#bulk')
        assert page.locator('#batchList section').count()==6
        page.click('#acceptBatch')
        assert counts() == [28,8,0]
        page.click('#undo')
        assert counts() == [22,14,0]
        page.fill('#query','apron')
        page.click('#bulk')
        assert page.locator('#batchList section').count()==1
        page.click('#acceptBatch')
        assert counts() == [23,13,0]
        page.click('#undo')
        page.fill('#query','')
        page.click('[data-row="2"]')
        assert page.is_disabled('#approve')
        page.click('[data-jump]')
        assert page.is_disabled('#approve')
        page.click('#hold')
        assert counts() == [23,12,1]
        page.click('[data-tab="held"]')
        page.click('#release')
        assert counts() == [22,14,0]
        page.click('#reset')
        page.click('#proceed')

        # A new collision must revoke previous approval and block both records.
        upload('id,product,email\n01, Box ,a@example.com\n02,Pen,b@example.com\n03,Ink,c@example.com')
        page.wait_for_selector('text=trial.csv')
        page.click('#approve')
        assert counts()==[3,0,0]
        page.click('[data-row="1"]')
        change_field(0,'01')
        assert counts()==[1,2,0]
        assert page.is_disabled('#approve')
        page.click('#export')
        assert rows('#ready')[1:]==[['03','Ink','c@example.com']]
        assert [r[1] for r in rows('#issues')[1:]]==['review','review','ready']
        page.click('#out [data-close]')
        page.click('#undo')
        assert counts()==[3,0,0]
        change_field(0,'01')
        page.click('#hold')
        assert counts()==[1,1,1]  # revocation survives when the conflict clears
        page.click('[data-row="0"]')
        page.click('#approve')
        assert counts()==[2,0,1]
        page.fill('#query','Pen')
        saved=snap()
        assert len(saved['payload']['decisions'])==2
        page.reload()
        resume(saved)
        page.wait_for_selector('text=Session restored.',strict=False)
        assert counts()==[2,0,1]
        assert page.input_value('#query')=='Pen'
        assert page.is_disabled('#undo')
        assert page.is_visible('#release')
        page.click('#release')
        assert counts()==[1,2,0]
        assert page.is_disabled('#approve')
        page.click('#undo')
        for variant in ('width','index','status','integrity','rule','conflict'):
            invalid=json.loads(json.dumps(saved))
            payload=invalid['payload']
            if variant=='width':
                payload['data']['rows'][0].pop()
            elif variant=='index':
                payload['decisions'][0][0]=100
            elif variant=='status':
                payload['decisions'][0][1]['status']='invalid'
            elif variant=='rule':
                payload['settings']['key']=-2
            elif variant=='conflict':
                payload['decisions'][1][1]['status']='ready'
                invalid['checksum']=page.evaluate('s=>checksum(s)',payload)
            else:
                payload['data']['rows'][0][1]='changed'
            page.evaluate('document.getElementById("notice").textContent=""')
            resume(invalid)
            page.wait_for_selector('#notice:visible')
            assert 'unchanged' in page.inner_text('#notice')
            assert counts()==[2,0,1]
            assert page.input_value('#query')=='Pen'
        page.reload()
        # Empty keys, malformed email, unknown columns, suspicious formulas,
        # duplicate rows, edited rows and changed keys never qualify for bulk approval.
        upload('id,product,email,code\n'
               '001, Desk ,a@EXAMPLE.NET,R\n'
               '002, Chair ,bad,K\n'
               '003, Table ,t@example.net,=7\n'
               '004, Arm ,u@example.net,W\n'
               '004, Arm ,u@example.net,W\n'
               '005, Hat ,h@example.net, J \n'
               ' 006 , Coat ,a@example.net,T\n'
               ', Rug ,b@example.net,X')
        page.wait_for_selector('text=trial.csv')
        page.click('#bulk')
        assert page.locator('#batchList section').count()==1
        page.click('#acceptBatch')
        assert counts()==[1,7,0]
        page.click('[data-row="3"]')
        assert page.is_disabled('#approve')
        page.click('[data-row="7"]')
        assert page.is_disabled('#approve')
        page.click('[data-row="0"]')
        change_field(1,'New name')
        assert page.is_hidden('#bulk')
        page.reload()
        # Two distinct source strings must never emit the same protected key.
        upload("id,product\n=7,Pen\n'=7,Ink")
        page.wait_for_selector('text=trial.csv')
        assert counts()==[0,2,0]
        assert page.is_disabled('#approve')
        # Check the advertised record limit and a saved batch with custom rules.
        source = 'id,product\r\n' + ''.join(f'{n:05},  Item  {n} \r\n' for n in range(5000))
        upload(source)
        page.wait_for_function("document.querySelector('#meta').textContent.includes('5000 rows')")
        assert counts()==[0,5000,0]
        page.click('#rules')
        page.uncheck('#email')
        page.click('#apply')
        page.fill('#query','Item 499')
        page.click('#bulk')
        assert page.locator('#batchList section').count()==11
        page.click('#acceptBatch')
        assert counts()==[11,4989,0]
        page.click('#next')
        saved=snap()
        page.reload()
        resume(saved)
        page.wait_for_selector('text=Session restored.')
        assert page.inner_text('#page')=='2 / 2'
        assert counts()==[11,4989,0]
        page.click('#rules')
        assert not page.is_checked('#email')
        page.click('#config [data-close]')
        page.click('#export')
        data=rows('#ready')
        assert len(data)==12
        assert data[-1]==['04999','Item 4999']
        page.click('#out [data-close]')
        upload(source+'05000,Last\r\n')
        page.wait_for_selector('#notice:visible')
        assert '5,000' in page.inner_text('#notice')
        assert counts()==[11,4989,0]
        # Issue categories partition the review queue. Search stays inside the
        # issue and persists across session reloads, while All clears the query.
        page.reload()
        assert page.locator('#priorities strong').all_text_contents()==['2','2','4','6']
        page.click('[data-issue="clash"]')
        assert page.locator('.record').count()==2
        page.fill('#query','Canvas')
        assert page.locator('.record').count()==1
        assert page.inner_text('#review h2')=='Row 09'
        triage=snap()
        page.reload()
        resume(triage)
        page.wait_for_selector('text=Session restored.')
        assert page.locator('[data-issue="clash"]').get_attribute('aria-pressed')=='true'
        assert page.input_value('#query')=='Canvas'
        page.click('#hold')
        assert page.locator('[data-issue="clash"] strong').inner_text()=='0'
        page.click('#undo')
        assert page.inner_text('#review h2')=='Row 09'
        page.click('[data-issue="all"]')
        assert page.input_value('#query')==''
        assert page.locator('.record').count()==8
        page.click('[data-issue="missing"]')
        assert page.locator('.record').count()==4
        page.click('[data-issue="format"]')
        assert page.locator('.record').count()==6
        page.click('[data-issue="duplicate"]')
        assert page.locator('.record').count()==2
        upload('id,email,product\n01,bad,=7\n02,bad,Tea\n03,,Car')
        page.wait_for_selector('[data-issue="formula"]')
        assert page.locator('#priorities strong').all_text_contents()==['1','1','1']
        page.click('[data-issue="formula"]')
        assert 'Check email' in page.inner_text('#review')
        page.click('[data-tab="all"]')
        # Keep a member without dismissing unrelated issues. A filtered view
        # must still show every member. Cancel and Undo are non-destructive.
        page.reload()
        page.click('[data-issue="clash"]')
        page.fill('#query','Canvas')
        page.click('#compare')
        assert page.locator('#matchGrid input').count()==2
        assert page.locator('#matchGrid .different').count()>0
        assert page.is_disabled('#resolve')
        page.check('#matchGrid input[value="8"]')
        page.click('#conflicts #matchActions [data-close]')
        assert counts()==[22,14,0]
        page.click('#compare')
        page.check('#matchGrid input[value="8"]')
        page.click('#resolve')
        assert counts()==[23,12,1]
        assert page.inner_text('#review h2')=='Row 09'
        page.click('#undo')
        assert counts()==[22,14,0]
        assert page.input_value('#query')=='Canvas'
        page.click('[data-issue="duplicate"]')
        page.click('#compare')
        assert page.locator('#matchGrid .different').count()==0
        page.check('#matchGrid input[value="25"]')
        page.click('#resolve')
        assert counts()==[23,12,1]
        page.click('#undo')
        upload('id,product,email\n'+''.join(f'01,Item {i},bad\n' for i in range(6)))
        page.wait_for_selector('text=trial.csv')
        page.set_viewport_size({'width':375,'height':812})
        page.click('#compare')
        assert page.locator('#matchGrid input').count()==4
        page.click('#matchNext')
        assert page.locator('#matchGrid input').count()==2
        page.check('#matchGrid input[value="5"]')
        assert 'still need review' in page.inner_text('#matchNotes')
        page.click('#matchPrev')
        assert page.evaluate('document.querySelector("#conflicts").scrollWidth<=document.querySelector("#conflicts").clientWidth')
        page.click('#resolve')
        assert counts()==[0,1,5]
        assert 'Check email' in page.inner_text('#review')
        page.click('#export')
        review=rows('#issues')
        assert len(review)==7
        assert [r[1] for r in review[1:]]==['held']*5+['review']
        page.click('#out [data-close]')
        page.click('#undo')
        assert counts()==[0,6,0]
        page.set_viewport_size({'width':1400,'height':950})
        # Standalone reconciliation is computed from all records even while
        # the app shows a single match. The report omits all raw field values.
        page.reload()
        page.click('#bulk')
        page.click('#acceptBatch')
        page.click('[data-issue="clash"]')
        page.click('#compare')
        page.check('#matchGrid input[value="2"]')
        page.click('#resolve')
        page.fill('#query','apron')
        assert page.locator('.record').count()==1

        def report():
            page.click('#export')
            with page.expect_download() as result:
                page.click('#report')
            page.click('#out [data-close]')
            assert result.value.suggested_filename=='tidyline-quality-report.html'
            doc=browser.new_page(viewport={'width':375,'height':812})
            doc.set_default_timeout(1800)
            doc.set_content(result.value.path().read_text(encoding='utf-8'))
            assert doc.locator('script,iframe,link').count()==0
            assert doc.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert 'orders@' not in doc.content()
            return doc

        doc=report()
        assert '80.6%' in doc.inner_text('.headline')
        assert '22 ready' in doc.inner_text('#before')
        assert '29 ready + 6 in review + 1 held = 36' in doc.inner_text('#reconciliation')
        assert doc.locator('#pending tbody tr').count()==6
        assert doc.locator('#held tbody tr').count()==1
        assert doc.inner_text('#held tbody th')=='9'
        assert doc.locator('tfoot td').all_text_contents()==['14','6','-8']
        assert 'Linen apron' not in doc.content()
        assert doc.pdf(format='A4').startswith(b'%PDF')
        doc.close()

        # A clean file has no fabricated issues, and embedded markup is never executed.
        page.reload()
        page.set_input_files('#file',{'name':'<i>source.csv','mimeType':'text/csv',
                                      'buffer':b'id,product\n1,<b>private</b>'})
        page.wait_for_selector('text=File review')
        doc=report()
        assert '100.0%' in doc.inner_text('.headline')
        assert not doc.locator('#pending,#held').count()
        assert 'private' not in doc.content()
        assert doc.locator('.meta i').count()==0
        assert '<i>source.csv' in doc.inner_text('.meta')
        doc.close()
        assert not errors, errors
        browser.close()
        print('Tidyline browser checks passed')

if __name__ == '__main__':
    checks()
