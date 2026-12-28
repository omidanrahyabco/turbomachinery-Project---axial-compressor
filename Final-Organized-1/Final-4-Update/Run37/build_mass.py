from pathlib import Path
s=Path('original.ccl').read_text()
i=s.index('          Option = Average Static Pressure');j=s.index('      END\n    END\n    BOUNDARY: Periodic',i)
s=s[:i]+"""          Option = Mass Flow Rate
          Mass Flow Rate = 0.559291992 [kg s^-1]
          Mass Flow Rate Area = As Specified
        END
"""+s[j:]
Path('m20.ccl').write_text(s.replace('Timescale Factor = 1.0','Timescale Factor = 0.35'))
