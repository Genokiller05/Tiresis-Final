import { TestBed } from '@angular/core/testing';

import { JsonStorageService } from './json-storage.service';

describe('JsonStorageService', () => {
  let service: JsonStorageService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(JsonStorageService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
