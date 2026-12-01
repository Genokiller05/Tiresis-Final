import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { Planes } from './planes';

describe('Planes', () => {
  let component: Planes;
  let fixture: ComponentFixture<Planes>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Planes],
      providers: [provideRouter([])]
    })
    .compileComponents();

    fixture = TestBed.createComponent(Planes);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
